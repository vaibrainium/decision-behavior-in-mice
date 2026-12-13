"""Paired uncertainty and multiseed held-out rescore for the top two all-trial joint models.

The biological estimand is the equal-mouse mean within-mouse held-out bits/trial difference between
``power_leak_urgency`` and the restricted ``power_ugm`` competitor.  Simulator seeds are averaged within mouse and
are never treated as biological replicates.  Fixed CV-fit parameters are rescored; no model is refit.

Usage:
  .venv/bin/python -m scripts.paper.joint_ranking_uncertainty --output NEW_DIRECTORY
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from scripts.ddm.fit_mouse_ddm import N_FOLDS, cv_folds, heldout_nll, select
from scripts.ddm.primacy import make_model
from scripts.ddm.pulse_joint_signatures import OPTIONS, model_path
from scripts.ddm.rescore_fits import inputs


LEADER = "power_leak_urgency"
COMPETITOR = "power_ugm"
FAMILIES = (LEADER, COMPETITOR)
DEFAULT_SEEDS = (12345, 23456, 34567, 45678, 56789)
BOOTSTRAP_SEED = 20261213


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score(output: Path, seeds: list[int]) -> pd.DataFrame:
    x = inputs()
    records = []
    for mouse in sorted(np.unique(x["subject_id"])):
        mouse_rows = np.flatnonzero(x["subject_id"] == mouse)
        folds = cv_folds(x["condition"][mouse_rows], N_FOLDS)
        rig = np.unique(x["data_source"][mouse_rows]).item()
        for fold in range(N_FOLDS):
            test = mouse_rows[folds == fold]
            for family in FAMILIES:
                full = model_path(family)(mouse)
                path = full.with_name(full.name.replace("_all.pkl", f"_cv{fold}.pkl"))
                with path.open("rb") as stream:
                    fit = pickle.load(stream)
                opt = {"fixed_guess_bias": False} | OPTIONS.get(family, {})
                assert fit["split"] == f"cv{fold}" and fit["n_test"] == len(test)
                assert fit["n_reps"] == 15 and fit["guess_model"] == "fast_only"
                assert bool(fit.get("nominal_input")) == opt.get("nominal_input", False)
                assert fit.get("front_end") == opt.get("front_end")
                assert bool(fit.get("ugm")) == opt.get("ugm", False)
                pulse_weight = bool(fit.get("pulse_weight"))
                n_pulse_times = int(fit.get("n_pulse_times") or 0)
                data, stimulus = select(
                    x,
                    test,
                    nominal=opt.get("nominal_input", False),
                    pulse_weight=pulse_weight,
                    pulse_times=n_pulse_times,
                )
                model = make_model(
                    fit["variant"],
                    rig,
                    fixed_guess_bias=opt["fixed_guess_bias"],
                    leak_bounds=opt.get("leak_bounds"),
                    responded=True,
                    extrema_samples=opt.get("extrema_samples", False),
                    nominal_input=opt.get("nominal_input", False),
                    front_end=opt.get("front_end"),
                    nominal_matched=opt.get("nominal_matched", False),
                    ugm=opt.get("ugm", False),
                    pulse_weight=pulse_weight,
                    n_pulse_times=n_pulse_times,
                )
                for seed in seeds:
                    recomputed = heldout_nll(
                        model,
                        fit["parameters"],
                        data,
                        stimulus,
                        n_reps=fit["n_reps"],
                        seed=seed,
                    )
                    records.append(
                        {
                            "family": family,
                            "mouse": mouse,
                            "fold": fold,
                            "seed": seed,
                            "n_test": len(test),
                            "stored_nll": float(fit["test_nll"]),
                            "recomputed_nll": recomputed,
                            "fit_path": str(path),
                        }
                    )
                model.simulator.clear_cache()
        print(mouse, "complete", flush=True)
    frame = pd.DataFrame(records)
    expected = 10 * N_FOLDS * len(FAMILIES) * len(seeds)
    assert len(frame) == expected
    assert not frame.duplicated(["family", "mouse", "fold", "seed"]).any()
    frame.to_csv(output / "fold_scores.csv.gz", index=False)
    return frame


def interval_row(delta: pd.Series, label: str, n_boot: int) -> tuple[dict, np.ndarray]:
    values = delta.to_numpy(float)
    result = stats.bootstrap(
        (values,),
        np.mean,
        n_resamples=n_boot,
        confidence_level=0.95,
        method="BCa",
        rng=np.random.default_rng(BOOTSTRAP_SEED),
    )
    distribution = np.asarray(result.bootstrap_distribution)
    percentile = np.quantile(distribution, [0.025, 0.975])
    mean, sd = float(values.mean()), float(values.std(ddof=1))
    sem = sd / np.sqrt(len(values))
    critical = stats.t.ppf(0.975, len(values) - 1)
    q1, q3 = np.quantile(values, [0.25, 0.75])
    iqr = q3 - q1
    outliers = int(((values < q1 - 1.5 * iqr) | (values > q3 + 1.5 * iqr)).sum())
    shapiro = stats.shapiro(values)
    wilcoxon = stats.wilcoxon(values, alternative="two-sided", method="exact")
    return (
        {
            "score_source": label,
            "definition": f"{LEADER} minus {COMPETITOR}; positive bits/trial favors leader",
            "n_mice": len(values),
            "mean_delta_bits_per_trial": mean,
            "sd_delta_bits_per_trial": sd,
            "median_delta_bits_per_trial": float(np.median(values)),
            "mice_favoring_leader": int((values > 0).sum()),
            "bca95_low": float(result.confidence_interval.low),
            "bca95_high": float(result.confidence_interval.high),
            "percentile95_low": float(percentile[0]),
            "percentile95_high": float(percentile[1]),
            "paired_t95_low": mean - critical * sem,
            "paired_t95_high": mean + critical * sem,
            "cohen_dz": mean / sd,
            "wilcoxon_w": float(wilcoxon.statistic),
            "wilcoxon_two_sided_p": float(wilcoxon.pvalue),
            "shapiro_w": float(shapiro.statistic),
            "shapiro_p": float(shapiro.pvalue),
            "iqr_outliers": outliers,
            "n_boot": n_boot,
            "bootstrap_seed": BOOTSTRAP_SEED,
        },
        distribution,
    )


def summarize(output: Path, frame: pd.DataFrame, seeds: list[int], n_boot: int) -> None:
    per_mouse_seed = (
        frame.groupby(["family", "mouse", "seed"], as_index=False)
        .agg(n_test=("n_test", "sum"), nll=("recomputed_nll", "sum"))
    )
    per_mouse_seed["bits_per_trial"] = -per_mouse_seed.nll / (per_mouse_seed.n_test * np.log(2))
    wide = per_mouse_seed.pivot(index=["mouse", "seed"], columns="family", values="bits_per_trial")
    wide["delta_bits_per_trial"] = wide[LEADER] - wide[COMPETITOR]
    wide.reset_index().to_csv(output / "per_mouse_seed_scores.csv", index=False)

    seed_summary = per_mouse_seed.groupby(["family", "seed"], as_index=False).agg(
        total_nll=("nll", "sum"), equal_mouse_bits_per_trial=("bits_per_trial", "mean")
    )
    seed_wide = seed_summary.pivot(index="seed", columns="family", values="equal_mouse_bits_per_trial")
    seed_wide["delta_bits_per_trial"] = seed_wide[LEADER] - seed_wide[COMPETITOR]
    seed_wide["leader_wins"] = seed_wide.delta_bits_per_trial > 0
    seed_wide.reset_index().to_csv(output / "seed_ranking.csv", index=False)

    multiseed_mouse = wide.delta_bits_per_trial.groupby("mouse").mean()
    multiseed_mouse.rename("delta_bits_per_trial").to_csv(output / "per_mouse_multiseed_delta.csv")

    stored = frame.drop_duplicates(["family", "mouse", "fold"])
    stored = stored.groupby(["family", "mouse"], as_index=False).agg(
        n_test=("n_test", "sum"), nll=("stored_nll", "sum")
    )
    stored["bits_per_trial"] = -stored.nll / (stored.n_test * np.log(2))
    stored_wide = stored.pivot(index="mouse", columns="family", values="bits_per_trial")
    stored_delta = stored_wide[LEADER] - stored_wide[COMPETITOR]

    rows, distributions = [], []
    for label, delta in (("stored_seed_12345", stored_delta), ("five_seed_mean", multiseed_mouse)):
        result, distribution = interval_row(delta, label, n_boot)
        rows.append(result)
        distributions.append(pd.DataFrame({"score_source": label, "bootstrap_mean": distribution}))
    pd.DataFrame(rows).to_csv(output / "paired_uncertainty.csv", index=False)
    pd.concat(distributions, ignore_index=True).to_csv(output / "bootstrap_distribution.csv.gz", index=False)

    original = frame[frame.seed == 12345]
    reproduction = original.assign(abs_error=lambda d: (d.recomputed_nll - d.stored_nll).abs())
    reproduction.to_csv(output / "stored_score_reproduction.csv", index=False)
    max_error = float(reproduction.abs_error.max())

    manifest = {
        "families": list(FAMILIES),
        "seeds": seeds,
        "n_reps": 15,
        "n_boot": n_boot,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "estimand": "equal-mouse mean within-mouse held-out bits/trial difference; leader minus competitor",
        "sampling_interval": "95% BCa bootstrap over the 10 paired mouse differences; seeds averaged within mouse",
        "monte_carlo": "fixed CV parameters rescored independently at five seeds; folds and seeds are not biological replicates",
        "max_abs_stored_reproduction_error_nll_per_fold": max_error,
        "base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "script_sha256": sha256(Path(__file__)),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")

    print("\nPAIRED UNCERTAINTY\n", pd.DataFrame(rows).to_string(index=False))
    print("\nSEED RANKING\n", seed_wide.to_string())
    print("\nmax |recomputed - stored| NLL per fold at seed 12345:", max_error)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--n-boot", type=int, default=100_000)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite {args.output}")
    args.output.mkdir(parents=True)
    frame = score(args.output, args.seeds)
    summarize(args.output, frame, args.seeds, args.n_boot)


if __name__ == "__main__":
    main()
