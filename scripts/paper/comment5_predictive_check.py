"""Run and summarize the matched Figure 5 predictions for Comment 5."""

import argparse
from contextlib import redirect_stdout
from io import StringIO
from importlib.metadata import version
import json
from pathlib import Path
import pickle
import subprocess
import warnings
import zlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch

from scripts.ddm import figure5_model_recovery as recovery
from scripts.ddm import pulse_dynamics_bridge as bridge
from scripts.ddm.pulse_joint_signatures import OPTIONS, model_path
from scripts.paper import pulse_model_primacy as onset
from scripts.paper.figure5_all_trials_bits import load_scores
from scripts.paper.preview_pulse_exponential import fit_exp

FAMILIES = ("power_leak_urgency", "power_urgency")
SEEDS = (0, 1)
REPS = 30
ARCHIVE = bridge.OUT
LABELS = {
    "data": ("Observed", "black", "o", "-"),
    FAMILIES[0]: ("Leak + urgency", "#0072B2", "s", "--"),
    FAMILIES[1]: ("Zero leak + urgency", "#B84B00", "^", "-."),
}


def audit(out):
    inputs = bridge.inputs()
    root = recovery.processed_root()
    with redirect_stdout(StringIO()):
        checked = recovery.audit(inputs, root)
    mice = recovery.mice(inputs)
    ranking, scores = load_scores()
    for family in FAMILIES:
        domain = scores[scores.family.eq(family)].set_index("mouse").n_heldout
        assert domain.to_dict() == checked["per_mouse_counts"]
    ranking[ranking.family.isin(FAMILIES)].to_csv(out / "figure5_model_ids.csv", index=False)
    records = []
    for family in FAMILIES:
        for mouse in mice:
            path = model_path(family)(mouse)
            assert path == recovery.family_fit_path(root, family, mouse)
            assert OPTIONS[family]["front_end"] == "power"
            fit = recovery.load_fit(root, family, mouse)
            assert fit["success"] and fit["n_train"] == checked["per_mouse_counts"][mouse]
            assert list(fit["free_parameters"]) == list(recovery.parameter_bounds(family))
            if family == FAMILIES[1]:
                assert fit["parameters"]["leak_rate"] == 0
            records.append({
                "family": family, "mouse": mouse, "variant": fit["variant"],
                "path": str(path), "sha256": bridge.sha(path), "n_train": fit["n_train"],
                "leak_rate": fit["parameters"]["leak_rate"],
                "fit_success": fit["success"],
            })
    pd.DataFrame(records).to_csv(out / "fit_audit.csv", index=False)
    shared = set(recovery.parameter_bounds(FAMILIES[1]))
    assert all(recovery.parameter_bounds(FAMILIES[0])[p] == recovery.parameter_bounds(FAMILIES[1])[p] for p in shared)
    files = [bridge.INPUT, bridge.TIMING, bridge.TRIAL_TABLE, Path(__file__),
             Path(onset.__file__), Path(bridge.__file__), Path(recovery.__file__),
             Path("scripts/paper/preview_pulse_exponential.py"),
             Path("scripts/ddm/primacy.py"), Path("scripts/ddm/fit_mouse_ddm.py"),
             Path("src/ddm/simulator.py"), Path("src/ddm/ddm.py")]
    settings = {
        "git_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "families": FAMILIES, "seeds": SEEDS, "reps_per_seed": REPS,
        "joint_trials": checked["n_trials"], "joint_trial_ids_sha256": checked["trial_ids_sha256"],
        "shared_parameter_bounds": recovery.parameter_bounds(FAMILIES[1]),
        "simulation_backend": "CUDA" if torch.cuda.is_available() else "CPU (Numba)",
        "package_versions": {name: version(name) for name in ["numpy", "pandas", "scipy", "statsmodels", "matplotlib", "torch", "numba"]},
        "cache_policy": "Fresh simulations for both families on the same backend. Historical metadata and estimators reused.",
        "sha256": {str(p): bridge.sha(p) for p in files},
        "primary_persistence_rmse": "Unweighted RMSE of gammaT/K over six 0.30–5.00 s bins, K estimated separately for each curve.",
        "exponential": "Archived fit_exp on unnormalized gammaT and actual mean delay per bin. Model-specific delays for each seed.",
        "reproduction_command": "CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=2 .venv/bin/python -m scripts.paper.comment5_predictive_check --output NEW_VERSIONED_DIRECTORY --run",
        "observed_interval_sources": {
            "onset": str(onset.ORDINAL / "influence_curves.csv"),
            "persistence": str(ARCHIVE / "data_bootstrap_readouts.csv"),
        },
        "difference_from_archive": "Both fits simulated anew. The winner onset archive also used CPU. The persistence archive used CUDA.",
    }
    (out / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")
    return mice


def run(out):
    (out / "onset").mkdir(parents=True, exist_ok=False)
    audit(out)
    onset.prepare(out / "onset")
    bridge.OUT = out / "persistence"
    (bridge.OUT / "cache").mkdir(parents=True)
    bridge.prepare(FAMILIES)
    onset.simulate(out / "onset", FAMILIES, SEEDS, REPS)
    onset.analyze(out / "onset", FAMILIES, SEEDS, REPS)
    for seed in SEEDS:
        bridge.simulate(FAMILIES, None, seed, REPS)
    bridge.analyze(FAMILIES, SEEDS, REPS, False)


def onset_tables(out):
    folder = out / "onset"
    observed = pd.read_csv(folder / "observed_cells.csv")
    mice = sorted(observed.mouse.unique())
    archived = pd.read_csv(onset.ORDINAL / "coefficients.csv")
    archived = archived.query("comparison == 'all_available_10' and objective == 'wls'").set_index("parameter")
    names = [f"baseline_{m}" for m in mice] + onset.TAIL
    archived_theta = archived.loc[names, "estimate"].to_numpy()
    fit = onset.fit(onset.prepare_ordinal(observed, mice), "wls", archived_theta)
    np.testing.assert_allclose(fit.theta, archived_theta, atol=1e-4, rtol=0)
    middle, slope = fit.theta[len(mice)+2:len(mice)+4]
    data = [{"family": "data", "seed": -1, "w_middle": middle, "slope_per_stage": slope,
             "n_success": sum(a["success"] for a in fit.attempts), "n_starts": len(fit.attempts)}]
    fits = pd.concat([pd.DataFrame(data), pd.read_csv(folder / "model_readout_by_seed.csv")])
    counts = observed.groupby(["mouse", "direction", "stage_index"], as_index=False).n.sum()
    counts = [counts.assign(family="data", seed=-1, n_raw=counts.n)]
    coverage = []
    for family in FAMILIES:
        for seed in SEEDS:
            for mouse in mice:
                path = folder / "simulation_cells" / f"{family}_{mouse}_seed{seed}_r{REPS}.csv"
                cells = pd.read_csv(path)
                record = json.loads(path.with_suffix(".json").read_text())
                assert record["fit_sha256"] == bridge.sha(model_path(family)(mouse))
                assert record["mouse_seed"] == zlib.crc32(f"{mouse}|primacy|{seed}".encode())
                assert record["n_eligible_simulated"] == cells.n_raw.sum()
                coverage.append(record)
                counts.append(cells.groupby(["mouse", "direction", "stage_index"], as_index=False)[["n", "n_raw"]].sum().assign(family=family, seed=seed))
    counts = pd.concat(counts, ignore_index=True)
    counts.to_csv(out / "figure4d_stage_counts.csv", index=False)
    pd.DataFrame(coverage).to_csv(out / "figure4d_simulation_coverage.csv", index=False)
    rows = []
    observed_intervals = pd.read_csv(onset.ORDINAL / "influence_curves.csv").query(
        "comparison == 'all_available_10' and objective == 'wls'"
    ).set_index("stage_index")
    for fit in fits.to_dict("records"):
        use = counts[(counts.family == fit["family"]) & (counts.seed == fit["seed"])]
        for index, label in enumerate(["Early", "Middle", "Late"], 1):
            eligible = use[use.stage_index == index]
            bounds = observed_intervals.loc[index, ["ci_lo", "ci_hi"]].to_dict() if fit["family"] == "data" else {}
            rows.append({**fit, "stage": label, "stage_index": index,
                         "pulse_effect_pp": fit["w_middle"] + fit["slope_per_stage"] * (index - 2),
                         "eligible_pulse_responses": eligible.n_raw.sum(),
                         "eligible_responses_total": use.n_raw.sum(), **bounds})
    result = pd.DataFrame(rows)
    result.to_csv(out / "figure4d_onset_estimates.csv", index=False)
    return result


def persistence_tables(out):
    from scripts.behavior.huk_shadlen_replication import load
    from scripts.behavior.pulse_decomposition import design

    folder = out / "persistence"
    result = pd.read_csv(folder / "all_readouts.csv").query("scope == 'all_coherences'").copy()
    archived = pd.read_csv(ARCHIVE / "data_readouts.csv")
    observed = result[result.family == "data"].sort_values("bin")
    pd.testing.assert_frame_equal(observed.reset_index(drop=True), archived.reset_index(drop=True), check_dtype=False, atol=1e-8)
    meta = pd.read_pickle(folder / "cache/metadata.pkl")
    sham = meta.loc[meta.pulse.eq(0), ["trial_id", "onset_s", "offset_s"]].sort_values("trial_id").reset_index(drop=True)
    archived_meta = pd.read_pickle(ARCHIVE / "cache/metadata.pkl")
    archived_sham = archived_meta.loc[archived_meta.pulse.eq(0), sham.columns].sort_values("trial_id").reset_index(drop=True)
    pd.testing.assert_frame_equal(sham, archived_sham, check_exact=True)
    sham.to_csv(out / "figure4e_sham_assignments.csv", index=False)
    obs_frame, _, _ = design(load())
    obs_delays = obs_frame.groupby("bin").rel_rt_s.mean()
    summaries, delays = [], []
    for (family, seed), g in result.groupby(["family", "seed"], sort=False):
        if family == "data":
            t = bridge.frame(meta)
            n_input, n_total, nonresponse = len(meta), len(meta), 0
        else:
            parts, n_total, nonresponse = [], 0, 0
            n_input = len(meta)
            for mouse in sorted(meta.mouse.unique()):
                path = folder / "cache" / f"{family}_{mouse}_seed{seed}_r{REPS}.pkl"
                with path.open("rb") as stream:
                    record = pickle.load(stream)
                assert record["fingerprint"]["fit_sha256"] == bridge.sha(model_path(family)(mouse))
                assert record["mouse_seed"] == zlib.crc32(f"{mouse}|{seed}".encode())
                assert record["fingerprint"]["seed"] == seed and record["reps"] == REPS
                outcomes = record["outcomes"]
                n_total += len(outcomes)
                nonresponse += (outcomes.choice < 0).sum()
                parts.append(bridge.frame(meta, outcomes))
            t = pd.concat(parts)
        counts = t.groupby("bin").size()
        assert np.array_equal(g.bin.map(counts).to_numpy(), g.n.to_numpy())
        coordinates = t.groupby("bin").rel_rt_s.mean()
        if family == "data":
            np.testing.assert_allclose(coordinates.loc[obs_delays.index], obs_delays, atol=1e-10)
        delays.append(g.assign(mean_delay_s=g.bin.map(coordinates)))
        primary = g[g.lo_s.ge(.3)].sort_values("bin")
        assert len(primary) == 6
        obs_primary = observed[observed.lo_s.ge(.3)]
        x = primary.bin.map(coordinates).to_numpy()
        try:
            with warnings.catch_warnings(record=True) as caught:
                f = fit_exp(x, primary.gammaT.to_numpy())
            status = "boundary" if f["boundary"] else "zero amplitude" if f["amplitude"] <= 0 else "usable"
            if not np.isfinite(list(f.values())).all():
                status = "nonfinite"
            if caught and status == "usable":
                status = "fit warning"
            notes = " | ".join(str(w.message) for w in caught)
        except (ValueError, RuntimeError, FloatingPointError) as exc:
            f, status, notes = {}, "failed", str(exc)
        summaries.append({
            "family": family, "seed": seed, "n_schedules": n_input, "n_outcomes": n_total,
            "n_nonresponses": nonresponse, "n_eligible_all_bins": int(g.n.sum()),
            "n_eligible_primary": int(primary.n.sum()), "K": g.K.iloc[0],
            "late_gammaT": primary.loc[primary.lo_s.ge(1.2), "gammaT"].mean(),
            "late_over_early": primary.loc[primary.lo_s.ge(1.2), "gammaT_over_K"].mean(),
            "normalized_rmse": np.sqrt(np.mean((primary.gammaT_over_K.to_numpy() - obs_primary.gammaT_over_K.to_numpy())**2)),
            "unnormalized_rmse": np.sqrt(np.mean((primary.gammaT.to_numpy() - obs_primary.gammaT.to_numpy())**2)),
            "primary_positive_coherence_slopes": bool(primary.positive_slope.all()),
            "pre_effect_coherence_slope": g.loc[g.bin.eq(0), "b1_per_pct"].item(),
            "exponential_status": status, "exponential_notes": notes, **f,
            "usable_tau_s": f.get("tau_s", np.nan) if status == "usable" else np.nan,
        })
    result = pd.concat(delays, ignore_index=True)
    boot = pd.read_csv(ARCHIVE / "data_bootstrap_readouts.csv").query("scope == 'all_coherences'")
    intervals = boot.groupby("bin").gammaT_over_K.quantile([.025, .975]).unstack()
    for quantile, name in [(.025, "ci_lo"), (.975, "ci_hi")]:
        result[name] = result.bin.map(intervals[quantile]).where(result.family.eq("data"))
    result.to_csv(out / "figure4e_persistence_estimates.csv", index=False)
    pd.DataFrame(summaries).to_csv(out / "figure4e_persistence_summary.csv", index=False)
    return result


def overlays(out, onset_estimates, persistence):
    for panel, data, x, y, xlabel, ylabel in [
        ("figure4d", onset_estimates, "stage_index", "pulse_effect_pp", "Pulse onset stage", "Pulse effect (percentage points of coherence)"),
        ("figure4e", persistence[persistence.lo_s.ge(.3)], "bin", "gammaT_over_K", "Pulse-to-response delay bin (s)", "Normalized dilution-adjusted effect (γT/K)"),
    ]:
        fig, ax = plt.subplots(figsize=(6.4, 3.9), layout="constrained")
        ax.axhline(0, color=".7", lw=.8)
        if panel == "figure4e":
            ax.axhline(1, color=".85", lw=.8)
        for family, (label, color, marker, linestyle) in LABELS.items():
            g = data[data.family.eq(family)]
            grouped = g.groupby(x)[y]
            m = grouped.mean()
            if family != "data":
                ax.vlines(m.index, grouped.min(), grouped.max(), color=color, lw=1.3)
            else:
                interval = g.set_index(x).reindex(m.index)
                ax.vlines(m.index, interval.ci_lo, interval.ci_hi, color=color, lw=1.0)
            ax.plot(m.index, m, label=label, color=color, marker=marker, ls=linestyle)
        if panel == "figure4d":
            ax.set_xticks([1, 2, 3], ["Early", "Middle", "Late"])
        else:
            ax.set_xticks(range(1, 7), ["0.30–0.60", "0.60–0.90", "0.90–1.20", "1.20–1.50", "1.50–2.10", "2.10–5.00"], rotation=20)
        ax.set(xlabel=xlabel, ylabel=ylabel)
        ax.legend(frameon=False)
        with plt.rc_context({"svg.fonttype": "none"}):
            fig.savefig(out / f"{panel}_overlay.svg")
            fig.savefig(out / f"{panel}_overlay.png", dpi=200)
        plt.close(fig)

    onset_estimates.groupby(["family", "stage_index", "stage"], as_index=False)[
        ["pulse_effect_pp", "slope_per_stage"]
    ].mean().to_csv(out / "figure4d_seed_mean.csv", index=False)
    mean = persistence.groupby(["family", "bin", "lo_s", "hi_s"], as_index=False)[
        ["gamma_pct", "gammaT", "gammaT_over_K"]
    ].mean()
    observed = mean[mean.family.eq("data")].set_index("bin").gammaT_over_K
    mean["normalized_error"] = mean.gammaT_over_K - mean.bin.map(observed)
    mean.to_csv(out / "figure4e_seed_mean.csv", index=False)
    scores = mean[mean.lo_s.ge(.3)].groupby("family").normalized_error.apply(lambda e: np.sqrt(np.mean(e**2)))
    scores.rename("normalized_rmse_of_seed_mean").to_csv(out / "figure4e_seed_mean_rmse.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--run", action="store_true", help="prepare and simulate a fresh run before summarizing")
    args = parser.parse_args()
    if args.run:
        run(args.output)
    else:
        audit(args.output)
    overlays(args.output, onset_tables(args.output), persistence_tables(args.output))
