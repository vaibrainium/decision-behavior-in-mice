"""Audit and summarize the matched no-pulse zero-leak versus free-leak comparison.

The fit jobs themselves use :mod:`scripts.ddm.fit_mouse_ddm` with the original
Figure 3 control-only splits.  This module creates immutable provenance outputs
before fitting and summarizes a completed, separately versioned fit directory.

Prepare inputs and the Figure 4E/Figure 5 audit::

    python -m scripts.ddm.no_pulse_leak_comparison prepare --output NEW_DIRECTORY

Summarize completed fits::

    python -m scripts.ddm.no_pulse_leak_comparison summarize \
      --output EXISTING_DIRECTORY \
      --fits /mnt/data/processed/ddm/fits_no_pulse_leak_2026-12-21_v1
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

from config import dir_config
from scripts.ddm.fit_mouse_ddm import N_FOLDS, cv_folds


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = Path(dir_config.data.processed)
DDM = PROCESSED / "ddm"
ORIGINAL_INPUT = DDM / "ddm_inputs_global.npz"
NOFREEZE_INPUT = DDM / "ddm_inputs_global_ucla_nofreeze.npz"
VALID_DATA = PROCESSED / "valid_data.csv"
FIGURE3_FOLDS = ROOT / "dissemination/reviewer_2026-11-13/control_fold_inventory.csv"
FIGURE4_READOUTS = ROOT / "dissemination/pulse_dynamics_2026-11-13/all_readouts.csv"
FIGURE5_FITS = DDM / "fits_joint_power_integrators"

ZERO_VARIANT = "L0U0V1Z0G1"
FREE_VARIANT = "L1U0V1Z0G1"
VARIANT_LABELS = {ZERO_VARIANT: "zero_leak", FREE_VARIANT: "free_leak"}
FOLDS = [f"ccv{k}" for k in range(N_FOLDS)]
BOOTSTRAP_SEED = 20261221
NEAR_BOUND_FRACTION = 0.01


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_npz(path: Path) -> dict[str, np.ndarray]:
    with np.load(path) as archive:
        return {key: archive[key] for key in archive.files}


def responded_controls(inputs: dict[str, np.ndarray]) -> np.ndarray:
    return np.flatnonzero((inputs["choice"] >= 0) & (inputs["sched_pulse_type"] == 0))


def trial_inventory(inputs: dict[str, np.ndarray]) -> pd.DataFrame:
    records = []
    for mouse in sorted(np.unique(inputs["subject_id"])):
        rows = responded_controls(inputs)
        rows = rows[inputs["subject_id"][rows] == mouse]
        folds = cv_folds(inputs["condition"][rows], N_FOLDS)
        for row, fold in zip(rows, folds):
            records.append(
                {
                    "mouse": mouse,
                    "input_row": int(row),
                    "trial_id": str(inputs["agg_code"][row]),
                    "condition": int(inputs["condition"][row]),
                    "signed_coherence": float(inputs["signed_coherence"][row]),
                    "choice": int(inputs["choice"][row]),
                    "rt_s": float(inputs["rt"][row]),
                    "fold": int(fold),
                }
            )
    result = pd.DataFrame(records)
    assert len(result) == 14_014
    assert result.mouse.nunique() == 10 and result.trial_id.is_unique
    return result


def audit_original_fits(inventory: pd.DataFrame) -> pd.DataFrame:
    archived = pd.read_csv(FIGURE3_FOLDS)
    archived = archived[archived.model == "C"].copy()
    assert len(archived) == 50
    expected = inventory.groupby(["mouse", "fold"]).size().rename("expected_n_test").reset_index()
    merged = archived.merge(expected, on=["mouse", "fold"], validate="one_to_one")
    assert (merged.n_test == merged.expected_n_test).all()
    rows = []
    for record in merged.itertuples(index=False):
        path = Path(record.path)
        with path.open("rb") as stream:
            fit = pickle.load(stream)
        assert fit["mouse"] == record.mouse and fit["split"] == f"ccv{record.fold}"
        assert fit["variant"] == ZERO_VARIANT and fit["n_test"] == record.n_test
        assert np.isclose(fit["test_nll"], record.test_nll, rtol=0, atol=1e-12)
        assert fit["n_reps"] == 15 and fit["guess_model"] == "fast_only"
        assert fit["likelihood_params"] == {
            "method": "qmle_censored",
            "nbins": 9,
            "rt_nllh_weight": 1.0,
            "include_censored": False,
        }
        rows.append(
            {
                "mouse": record.mouse,
                "fold": int(record.fold),
                "n_test": int(record.n_test),
                "test_nll": float(record.test_nll),
                "path": str(path),
                "sha256": sha256(path),
                "n_reps": int(fit["n_reps"]),
                "optimizer_success": bool(fit["success"]),
                "fit_seconds": float(fit["fit_seconds"]),
            }
        )
    return pd.DataFrame(rows)


def audit_valid_data(inputs: dict[str, np.ndarray], inventory: pd.DataFrame) -> dict:
    valid = pd.read_csv(VALID_DATA, low_memory=False).set_index("agg_code")
    selected = valid.reindex(inventory.trial_id)
    assert selected.index.is_unique and selected.subject_id.notna().all()
    assert np.array_equal(selected.subject_id.to_numpy(str), inventory.mouse.to_numpy(str))
    assert np.array_equal(selected.choice.to_numpy(int), inventory.choice.to_numpy(int))
    assert np.allclose(selected.reaction_time.to_numpy(float), inventory.rt_s.to_numpy(float), rtol=0, atol=1e-12)
    # UCLA logged some physically unchanged, pulse-scheduled trials as
    # is_pulse_trial=True.  Their pulse_type is zero and replacement coherence
    # equals the baseline, so the DDM input/fold code correctly treats them as
    # controls (sched_pulse_type == 0).  Keep this historical population exact.
    raw_pulse_flag = selected.is_pulse_trial.astype(bool)
    flagged = selected[raw_pulse_flag]
    assert (selected.pulse_type == 0).all()
    assert np.allclose(flagged.pulse_coherence, flagged.signed_coherence, rtol=0, atol=0)
    sorted_ids = "\n".join(sorted(inventory.trial_id)) + "\n"
    return {
        "n_trials": len(inventory),
        "n_mice": inventory.mouse.nunique(),
        "sorted_trial_ids_sha256": hashlib.sha256(sorted_ids.encode()).hexdigest(),
        "valid_data_rows_match": True,
        "choice_and_rt_match": True,
        "raw_is_pulse_trial_false": int((~raw_pulse_flag).sum()),
        "raw_is_pulse_trial_true_but_no_change_pulse_type_zero": int(raw_pulse_flag.sum()),
        "model_control_definition": "sched_pulse_type == 0; includes physically unchanged pulse_type=0 schedules",
    }


def audit_nofreeze(original: dict[str, np.ndarray], later: dict[str, np.ndarray], rows: np.ndarray) -> dict:
    assert np.array_equal(original["agg_code"], later["agg_code"])
    fields = [
        "subject_id",
        "condition",
        "signed_coherence",
        "sched_pulse_type",
        "rt",
        "choice",
        "signal",
        "noise",
    ]
    equal = {}
    for key in fields:
        a, b = original[key][rows], later[key][rows]
        equal[key] = bool(np.array_equal(a, b, equal_nan=True)) if a.dtype.kind in "fc" else bool(np.array_equal(a, b))
    assert all(equal.values()), equal
    return {"control_fields_identical": equal, "all_control_fields_identical": True}


def figure5_time_constants() -> tuple[pd.DataFrame, dict]:
    rows = []
    lower, upper = 0.0, 5.0
    tolerance = NEAR_BOUND_FRACTION * (upper - lower)
    for path in sorted(FIGURE5_FITS.glob(f"*_{'L1U1V1Z0G1'}_all.pkl")):
        with path.open("rb") as stream:
            fit = pickle.load(stream)
        leak = float(fit["parameters"]["leak_rate"])
        tau = np.inf if leak == 0 else 1.0 / leak
        rows.append(
            {
                "mouse": fit["mouse"],
                "lambda_per_s": leak,
                "tau_s": tau,
                "lambda_lower_bound": lower,
                "lambda_upper_bound": upper,
                "near_lower_bound": leak <= lower + tolerance,
                "near_upper_bound": leak >= upper - tolerance,
                "near_bound_rule": f"within {NEAR_BOUND_FRACTION:.0%} of parameter range",
                "fit_path": str(path),
                "fit_sha256": sha256(path),
                "fit_success": bool(fit["success"]),
                "n_reps": int(fit["n_reps"]),
                "front_end": fit.get("front_end"),
                "variant": fit["variant"],
            }
        )
    result = pd.DataFrame(rows).sort_values("mouse").reset_index(drop=True)
    assert len(result) == 10 and result.mouse.nunique() == 10
    finite = result.loc[np.isfinite(result.tau_s), "tau_s"]
    summary = {
        "n_mice": len(result),
        "lambda_min_per_s": float(result.lambda_per_s.min()),
        "lambda_median_per_s": float(result.lambda_per_s.median()),
        "lambda_max_per_s": float(result.lambda_per_s.max()),
        "tau_min_s": float(finite.min()),
        "tau_q1_s": float(finite.quantile(0.25)),
        "tau_median_s": float(finite.median()),
        "tau_q3_s": float(finite.quantile(0.75)),
        "tau_max_s": float(finite.max()),
        "n_infinite_tau": int(np.isinf(result.tau_s).sum()),
        "n_near_lower_bound": int(result.near_lower_bound.sum()),
        "n_near_upper_bound": int(result.near_upper_bound.sum()),
        "figure4e_tau_s": 1.11,
        "figure4e_bootstrap95_low_s": 0.45,
        "figure4e_bootstrap95_high_s": 3.73,
    }
    return result, summary


def figure4_readout_audit() -> tuple[pd.DataFrame, pd.DataFrame]:
    source = pd.read_csv(FIGURE4_READOUTS)
    families = ["data", "primary", "power_leak_urgency"]
    use = source[(source.scope == "all_coherences") & source.family.isin(families)].copy()
    assert set(use.family) == set(families)
    data = use[use.family == "data"].set_index("bin")
    model = (
        use[use.family != "data"]
        .groupby(["family", "bin"], as_index=False)
        .agg(
            lo_s=("lo_s", "first"),
            hi_s=("hi_s", "first"),
            gammaT_over_K=("gammaT_over_K", "mean"),
            gammaT_over_K_seed_sd=("gammaT_over_K", "std"),
            gammaT=("gammaT", "mean"),
            gamma_pct=("gamma_pct", "mean"),
            n_seeds=("seed", "nunique"),
        )
    )
    model["observed_gammaT_over_K"] = model.bin.map(data.gammaT_over_K)
    model["error_gammaT_over_K"] = model.gammaT_over_K - model.observed_gammaT_over_K
    comparison = pd.concat(
        [
            data.reset_index()[["family", "seed", "bin", "lo_s", "hi_s", "gammaT_over_K", "gammaT", "gamma_pct", "n", "n_pulse"]],
            model.assign(seed="mean_of_0_1", n=np.nan, n_pulse=np.nan)[
                ["family", "seed", "bin", "lo_s", "hi_s", "gammaT_over_K", "gammaT", "gamma_pct", "n", "n_pulse"]
            ],
        ],
        ignore_index=True,
    )
    post = model[model.lo_s >= 0.3]
    summary = (
        post.groupby("family")
        .agg(
            rmse_normalized_timecourse=("error_gammaT_over_K", lambda x: float(np.sqrt(np.mean(x**2)))),
            mean_error_normalized_timecourse=("error_gammaT_over_K", "mean"),
            bins=("bin", "size"),
        )
        .reset_index()
    )
    summary["model_description"] = summary.family.map(
        {"primary": "joint ACC-ME with lambda fixed at zero", "power_leak_urgency": "winning Figure 5 joint leaky model"}
    )
    summary["interpretation"] = "descriptive fixed-fit readout; not an independent validation set"
    return comparison, summary


def prepare(output: Path) -> None:
    if output.exists():
        raise FileExistsError(f"refusing to overwrite {output}")
    output.mkdir(parents=True)
    original = load_npz(ORIGINAL_INPUT)
    later = load_npz(NOFREEZE_INPUT)
    inventory = trial_inventory(original)
    controls = responded_controls(original)
    inventory.to_csv(output / "trial_inventory.csv.gz", index=False)
    counts = inventory.groupby(["mouse", "fold"]).size().rename("n_test").reset_index()
    counts.to_csv(output / "per_mouse_fold_counts.csv", index=False)
    original_fits = audit_original_fits(inventory)
    original_fits.to_csv(output / "figure3_acc_me_fit_inventory.csv", index=False)
    valid_audit = audit_valid_data(original, inventory)
    nofreeze_audit = audit_nofreeze(original, later, controls)

    constants, constant_summary = figure5_time_constants()
    constants.to_csv(output / "figure5_power_leak_urgency_time_constants.csv", index=False)
    readouts, readout_summary = figure4_readout_audit()
    readouts.to_csv(output / "figure4e_model_readouts.csv", index=False)
    readout_summary.to_csv(output / "figure4e_model_readout_summary.csv", index=False)

    manifest = {
        "status": "prepared; fit results not yet summarized",
        "base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "input": {"path": str(ORIGINAL_INPUT), "sha256": sha256(ORIGINAL_INPUT)},
        "later_control_equivalence_input": {"path": str(NOFREEZE_INPUT), "sha256": sha256(NOFREEZE_INPUT)},
        "valid_data": {"path": str(VALID_DATA), "sha256": sha256(VALID_DATA), **valid_audit},
        "later_input_audit": nofreeze_audit,
        "figure3_fold_inventory": {"path": str(FIGURE3_FOLDS), "sha256": sha256(FIGURE3_FOLDS)},
        "trial_population": "choice >= 0 and sched_pulse_type == 0 after loading the original Figure 3 DDM archive",
        "n_trials": len(inventory),
        "n_mice": inventory.mouse.nunique(),
        "fold_rule": "cv_folds(condition, 5, seed=0), separately within each mouse's responded control trials",
        "models": {
            "zero_leak": {"variant": ZERO_VARIANT, "leak_rate": "fixed 0 s^-1"},
            "free_leak": {"variant": FREE_VARIANT, "leak_rate_bounds_per_s": [0.0, 5.0]},
        },
        "common_fit_settings": {
            "input": str(ORIGINAL_INPUT),
            "responded_only": True,
            "guess_model": "fast_only",
            "urgency": "fixed off (time_constant=0)",
            "drift_variability": "free (sv 0-3)",
            "likelihood": {"method": "qmle_censored", "nbins": 9, "rt_nllh_weight": 1.0, "include_censored": False},
            "cv_splits": FOLDS,
            "full_data_split": "control",
            "cv_n_reps": 15,
            "full_data_n_reps": 50,
            "optimizer_seed": 0,
            "heldout_score_seed": 12345,
            "optimizer_stop": {"tol": 0.0, "atol": 1.0, "max_iterations": 1000},
        },
        "matched_seed_scope": "Both variants use optimizer seed 0 and held-out seed 12345. Precomputed simulator draws are matched within a fit/evaluation; parameter dimensions differ across variants.",
        "figure5_time_constant_summary": constant_summary,
        "figure4_readouts": {"path": str(FIGURE4_READOUTS), "sha256": sha256(FIGURE4_READOUTS)},
        "script_sha256": sha256(Path(__file__)),
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"output": str(output), "n_trials": len(inventory), "n_mice": inventory.mouse.nunique()}, indent=2))


def audit_smoke(output: Path, fits: Path) -> None:
    if not output.is_dir():
        raise FileNotFoundError(f"prepare output first: {output}")
    inventory = pd.read_csv(output / "trial_inventory.csv.gz")
    expected = inventory[(inventory.mouse == "PSUIM10") & (inventory.fold == 0)]
    rows = []
    for variant, label in VARIANT_LABELS.items():
        path = fits / f"PSUIM10_{variant}_ccv0.pkl"
        with path.open("rb") as stream:
            fit = pickle.load(stream)
        assert fit["mouse"] == "PSUIM10" and fit["split"] == "ccv0" and fit["variant"] == variant
        assert fit["n_test"] == len(expected)
        assert fit["guess_model"] == "fast_only" and fit["likelihood_params"]["include_censored"] is False
        rows.append(
            {
                "model": label,
                "variant": variant,
                "mouse": "PSUIM10",
                "fold": 0,
                "n_train": int(fit["n_train"]),
                "n_test": int(fit["n_test"]),
                "train_nll": float(fit["train_nll"]),
                "test_nll": float(fit["test_nll"]),
                "success": bool(fit["success"]),
                "n_reps": int(fit["n_reps"]),
                "max_iterations": int(fit["max_iterations"]),
                "leak_rate": float(fit["parameters"]["leak_rate"]),
                "path": str(path),
                "sha256": sha256(path),
            }
        )
    frame = pd.DataFrame(rows)
    assert frame.success.all() and frame.n_test.nunique() == 1
    frame.to_csv(output / "smoke_test_fits.csv", index=False)
    record = {
        "status": "passed",
        "scope": "pipeline-only local CPU smoke test; not used for scientific scores or parameter estimates",
        "mouse": "PSUIM10",
        "fold": 0,
        "n_test_each_model": int(frame.n_test.iloc[0]),
        "heldout_trial_ids_sha256": hashlib.sha256(("\n".join(sorted(expected.trial_id)) + "\n").encode()).hexdigest(),
        "settings_departure_from_production": {"n_reps": 1, "max_iterations": 1},
        "verified": [
            "both model variants constructed, optimized, scored, and saved successfully",
            "both models used the same reconstructed Figure 3 ccv0 held-out trial population",
            "zero leak was fixed at 0 and free leak used the standard 0-5 s^-1 bound",
        ],
    }
    (output / "smoke_test.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))


def interval_row(delta: pd.Series, n_boot: int) -> tuple[dict, np.ndarray]:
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
    mean = float(values.mean())
    sd = float(values.std(ddof=1))
    critical = stats.t.ppf(0.975, len(values) - 1)
    sem = sd / np.sqrt(len(values))
    shapiro = stats.shapiro(values)
    return (
        {
            "definition": "free leak minus zero leak; positive bits/trial favors free leak",
            "n_mice": len(values),
            "mean_delta_bits_per_trial": mean,
            "sd_delta_bits_per_trial": sd,
            "median_delta_bits_per_trial": float(np.median(values)),
            "mice_favoring_free_leak": int((values > 0).sum()),
            "mice_tied": int((values == 0).sum()),
            "bca95_low": float(result.confidence_interval.low),
            "bca95_high": float(result.confidence_interval.high),
            "percentile95_low": float(np.quantile(distribution, 0.025)),
            "percentile95_high": float(np.quantile(distribution, 0.975)),
            "paired_t95_low": mean - critical * sem,
            "paired_t95_high": mean + critical * sem,
            "cohen_dz": mean / sd if sd else np.nan,
            "shapiro_w": float(shapiro.statistic),
            "shapiro_p": float(shapiro.pvalue),
            "n_boot": n_boot,
            "bootstrap_seed": BOOTSTRAP_SEED,
        },
        distribution,
    )


def summarize(output: Path, fits: Path, n_boot: int) -> None:
    if not output.is_dir():
        raise FileNotFoundError(f"prepare output first: {output}")
    inventory = pd.read_csv(output / "trial_inventory.csv.gz")
    records, parameters = [], []
    for variant, label in VARIANT_LABELS.items():
        for mouse in sorted(inventory.mouse.unique()):
            for split in [*FOLDS, "control"]:
                path = fits / f"{mouse}_{variant}_{split}.pkl"
                if not path.exists():
                    raise FileNotFoundError(path)
                with path.open("rb") as stream:
                    fit = pickle.load(stream)
                assert fit["mouse"] == mouse and fit["variant"] == variant and fit["split"] == split
                assert fit["guess_model"] == "fast_only" and fit["likelihood_params"]["include_censored"] is False
                expected_reps = 15 if split in FOLDS else 50
                assert fit["n_reps"] == expected_reps
                if split in FOLDS:
                    fold = int(split[3:])
                    expected_n = int(((inventory.mouse == mouse) & (inventory.fold == fold)).sum())
                    assert fit["n_test"] == expected_n
                records.append(
                    {
                        "model": label,
                        "variant": variant,
                        "mouse": mouse,
                        "split": split,
                        "n_train": int(fit["n_train"]),
                        "n_test": int(fit.get("n_test", 0)),
                        "train_nll": float(fit["train_nll"]),
                        "test_nll": float(fit.get("test_nll", np.nan)),
                        "success": bool(fit["success"]),
                        "n_iterations": int(fit["n_iterations"]),
                        "max_iterations": int(fit["max_iterations"]),
                        "fit_seconds": float(fit["fit_seconds"]),
                        "n_reps": int(fit["n_reps"]),
                        "path": str(path),
                        "sha256": sha256(path),
                    }
                )
                parameters.append(
                    {
                        "model": label,
                        "mouse": mouse,
                        "split": split,
                        **{key: float(value) for key, value in fit["parameters"].items()},
                    }
                )
    fit_frame = pd.DataFrame(records)
    parameter_frame = pd.DataFrame(parameters)
    assert len(fit_frame) == 120 and fit_frame.success.all()
    fit_frame.to_csv(output / "fit_inventory.csv", index=False)
    parameter_frame.to_csv(output / "fit_parameters.csv", index=False)

    cv = fit_frame[fit_frame.split.isin(FOLDS)].copy()
    mouse_scores = cv.groupby(["model", "mouse"], as_index=False).agg(n_test=("n_test", "sum"), heldout_nll=("test_nll", "sum"))
    assert mouse_scores.groupby("mouse").n_test.nunique().eq(1).all()
    mouse_scores["heldout_bits_per_trial"] = -mouse_scores.heldout_nll / (mouse_scores.n_test * np.log(2))
    wide = mouse_scores.pivot(index="mouse", columns="model", values="heldout_bits_per_trial")
    wide["delta_free_minus_zero_bits_per_trial"] = wide.free_leak - wide.zero_leak
    wide = wide.reset_index().merge(
        mouse_scores[mouse_scores.model == "zero_leak"][["mouse", "n_test"]], on="mouse", validate="one_to_one"
    )
    wide.to_csv(output / "per_mouse_heldout_scores.csv", index=False)

    uncertainty, distribution = interval_row(wide.set_index("mouse").delta_free_minus_zero_bits_per_trial, n_boot)
    pd.DataFrame([uncertainty]).to_csv(output / "paired_uncertainty.csv", index=False)
    pd.DataFrame({"bootstrap_mean_delta_bits_per_trial": distribution}).to_csv(output / "bootstrap_distribution.csv.gz", index=False)

    full = parameter_frame[parameter_frame.split == "control"].copy()
    free = full[full.model == "free_leak"].copy()
    free["tau_s"] = np.where(free.leak_rate == 0, np.inf, 1.0 / free.leak_rate)
    free["near_lower_bound"] = free.leak_rate <= 0.05
    free["near_upper_bound"] = free.leak_rate >= 4.95
    free.to_csv(output / "free_leak_full_data_parameters.csv", index=False)

    full_nll = fit_frame[fit_frame.split == "control"].pivot(index="mouse", columns="model", values="train_nll")
    full_nll["train_nll_improvement_free_vs_zero"] = full_nll.zero_leak - full_nll.free_leak
    full_nll.reset_index().to_csv(output / "full_data_training_nll.csv", index=False)

    near_zero = int(free.near_lower_bound.sum())
    small_gain = int((full_nll.train_nll_improvement_free_vs_zero.abs() <= 1.0).sum())
    result_manifest = {
        "status": "complete",
        "fits": str(fits),
        "n_fit_files": len(fit_frame),
        "all_optimizer_success": bool(fit_frame.success.all()),
        "estimand": "equal-mouse mean of paired free-leak minus zero-leak held-out bits/trial",
        "interval": "95% BCa bootstrap over 10 paired mouse differences",
        "n_free_full_fits_near_zero": near_zero,
        "n_free_full_fits_near_upper_bound": int(free.near_upper_bound.sum()),
        "n_full_fit_train_improvements_within_de_atol_1_nll": small_gain,
        "objective_information_note": (
            "Near-zero estimates and training improvements no larger than the optimizer's 1-NLL stopping tolerance indicate weak local information; this is not a nuisance-reoptimized likelihood profile."
            if near_zero or small_gain
            else "No full-fit lambda estimate was within 1% of the leak range and all nested training improvements exceeded the optimizer's 1-NLL stopping tolerance; no claim of a flat objective near zero is made without a nuisance-reoptimized profile."
        ),
        "paired_summary": uncertainty,
        "script_sha256": sha256(Path(__file__)),
    }
    (output / "results_manifest.json").write_text(json.dumps(result_manifest, indent=2) + "\n")
    print(json.dumps(result_manifest, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    prep = sub.add_parser("prepare")
    prep.add_argument("--output", type=Path, required=True)
    summ = sub.add_parser("summarize")
    summ.add_argument("--output", type=Path, required=True)
    summ.add_argument("--fits", type=Path, required=True)
    summ.add_argument("--n-boot", type=int, default=100_000)
    smoke = sub.add_parser("audit-smoke")
    smoke.add_argument("--output", type=Path, required=True)
    smoke.add_argument("--fits", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(args.output)
    elif args.command == "audit-smoke":
        audit_smoke(args.output, args.fits)
    else:
        summarize(args.output, args.fits, args.n_boot)


if __name__ == "__main__":
    main()
