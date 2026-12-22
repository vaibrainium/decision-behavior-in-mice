"""Aggregate and plot the six-family Figure 5 recovery experiment.

The two synthetic replicates are averaged within mouse before cohort summaries.
This script requires all 720 fits and refuses to aggregate candidates that did
not use exactly the same checksummed synthetic pair.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pickle
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from scripts.ddm.figure5_model_recovery import (
    AT_BOUND,
    DATASETS,
    FAMILIES,
    FAMILY_ORDER,
    FIT_SEED,
    N_REPLICATES,
    N_REPS,
    OUTPUT,
    SCORE_SEED,
    fit_grid,
    fit_path,
    ids_digest,
    load_inputs,
    parameter_bounds,
    processed_root,
    responded_only,
    sha256,
)
from scripts.ddm.figure5_model_recovery_profile import output_path as profile_fit_path, read_selection


BOOTSTRAP_SEED = 20261222
BOOTSTRAP_REPS = 100000
PROFILE_POINTS = 7
LABELS = {
    "power_leak_urgency": "Power L+U",
    "power_urgency": "Power U",
    "power_leak": "Power L",
    "leak_urgency": "Linear L+U",
    "power_ugm": "Power UGM",
    "norm_leak": "Norm L",
}


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bca(values: np.ndarray) -> tuple[float, float]:
    values = np.asarray(values, dtype=float)
    if len(values) < 2 or np.all(values == values[0]):
        return float(values[0]), float(values[0])
    result = stats.bootstrap(
        (values,), np.mean, n_resamples=BOOTSTRAP_REPS,
        confidence_level=0.95, method="BCa",
        rng=np.random.default_rng(BOOTSTRAP_SEED),
    )
    return float(result.confidence_interval.low), float(result.confidence_interval.high)


def load_results(inputs: dict, fit_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    records, params = [], []
    jobs = fit_grid(inputs)
    for job in jobs:
        path = fit_path(fit_dir, job)
        if not path.exists():
            raise FileNotFoundError(f"missing recovery fit: {path}")
        with path.open("rb") as stream:
            result = pickle.load(stream)
        for key in ("mouse", "generator", "candidate", "replicate"):
            if result[key] != job[key]:
                raise ValueError(f"{path}: {key} mismatch")
        if not np.isfinite(result["test_nll"]):
            raise ValueError(f"{path}: non-finite held-out score")
        records.append({
            "mouse": result["mouse"],
            "generator": result["generator"],
            "candidate": result["candidate"],
            "replicate": int(result["replicate"]),
            "n_train": int(result["n_train"]),
            "n_test": int(result["n_test"]),
            "train_nll": float(result["train_nll"]),
            "test_nll": float(result["test_nll"]),
            "test_bits_per_trial": float(result["test_bits_per_trial"]),
            "truth_train_nll": result.get("truth_train_nll"),
            "truth_test_nll": result.get("truth_test_nll"),
            "success": bool(result["success"]),
            "n_iterations": int(result["n_iterations"]),
            "fit_seconds": float(result["fit_seconds"]),
            "dataset_file": result["dataset_file"],
            "dataset_file_sha256": result["dataset_file_sha256"],
            "dataset_content_sha256": result["dataset_content_sha256"],
            "train_trial_ids_sha256": result["train_trial_ids_sha256"],
            "test_trial_ids_sha256": result["test_trial_ids_sha256"],
            "generation_seed_train": int(result["generation_seed_train"]),
            "generation_seed_test": int(result["generation_seed_test"]),
            "fit_seed": int(result["fit_seed"]),
            "score_seed": int(result["score_seed"]),
            "path": str(path),
            "sha256": sha256(path),
        })
        bounds = parameter_bounds(result["candidate"])
        for name in result["free_parameters"]:
            value = float(result["parameters"][name])
            lo, hi = bounds[name]
            near = "lower" if value <= lo + AT_BOUND * (hi - lo) else "upper" if value >= hi - AT_BOUND * (hi - lo) else ""
            params.append({
                "mouse": result["mouse"], "generator": result["generator"], "candidate": result["candidate"],
                "replicate": int(result["replicate"]), "parameter": name, "estimate": value,
                "generating_value": float(result["true_parameters"].get(name, np.nan)),
                "lower_bound": lo, "upper_bound": hi, "near_bound": near,
            })
    scores = pd.DataFrame(records)
    parameters = pd.DataFrame(params)
    if len(scores) != 720 or scores.duplicated(["mouse", "generator", "candidate", "replicate"]).any():
        raise AssertionError("expected 720 unique recovery fits")
    pair_cols = [
        "n_train", "n_test", "dataset_file", "dataset_file_sha256", "dataset_content_sha256",
        "train_trial_ids_sha256", "test_trial_ids_sha256", "generation_seed_train", "generation_seed_test",
    ]
    paired = scores.groupby(["mouse", "generator", "replicate"])[pair_cols].nunique(dropna=False)
    if not (paired == 1).all().all():
        raise AssertionError("candidates did not fit identical saved synthetic data")
    if not (scores.groupby(["mouse", "generator", "replicate"]).candidate.nunique() == 6).all():
        raise AssertionError("a synthetic pair is missing candidates")
    if set(scores.fit_seed) != {FIT_SEED} or set(scores.score_seed) != {SCORE_SEED}:
        raise AssertionError("fit or score seeds differ from the registered settings")
    return scores, parameters


def rank_scores(scores: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    keys = ["mouse", "generator", "replicate"]
    ranked = scores.copy()
    ranked["rank"] = ranked.groupby(keys).test_bits_per_trial.rank(method="min", ascending=False).astype(int)
    winner = ranked.loc[ranked.groupby(keys).test_bits_per_trial.idxmax()].copy()
    winner = winner.rename(columns={"candidate": "winner", "test_bits_per_trial": "winner_bits_per_trial"})
    winner["recovered"] = winner.winner == winner.generator
    truth = scores[scores.candidate == scores.generator][keys + ["test_bits_per_trial"]].rename(columns={"test_bits_per_trial": "generator_bits_per_trial"})
    winner = winner.merge(truth, on=keys, validate="one_to_one")
    winner["winner_minus_generator_bits_per_trial"] = winner.winner_bits_per_trial - winner.generator_bits_per_trial
    confusion = pd.crosstab(winner.generator, winner.winner).reindex(index=FAMILY_ORDER, columns=FAMILY_ORDER, fill_value=0)
    rates = confusion.div(confusion.sum(axis=1), axis=0)
    mouse = winner.groupby(["generator", "mouse"], as_index=False).agg(
        recovery_rate=("recovered", "mean"),
        n_replicates=("replicate", "size"),
        mean_winner_gap_bits_per_trial=("winner_minus_generator_bits_per_trial", "mean"),
    )
    return ranked, winner, confusion, rates, mouse


def recovery_summary(winner: pd.DataFrame) -> pd.DataFrame:
    mouse = winner.groupby(["generator", "mouse"]).recovered.mean().unstack("mouse")
    rows = []
    for generator in FAMILY_ORDER:
        values = mouse.loc[generator].to_numpy(float)
        lo, hi = bca(values)
        rows.append({
            "generator": generator,
            "n_pairs": int((winner.generator == generator).sum()),
            "n_recovered": int(winner.loc[winner.generator == generator, "recovered"].sum()),
            "recovery_rate_pair_level": float(winner.loc[winner.generator == generator, "recovered"].mean()),
            "equal_mouse_mean_recovery_rate": float(values.mean()),
            "bca95_low": lo,
            "bca95_high": hi,
        })
    return pd.DataFrame(rows)


def score_gaps(scores: pd.DataFrame) -> pd.DataFrame:
    keys = ["mouse", "generator", "replicate"]
    wide = scores.pivot(index=keys, columns="candidate", values="test_bits_per_trial")
    rows = []
    for key, values in wide.iterrows():
        mouse, generator, replicate = key
        for candidate in FAMILY_ORDER:
            rows.append({
                "mouse": mouse, "generator": generator, "replicate": replicate, "candidate": candidate,
                "generator_minus_candidate_bits_per_trial": float(values[generator] - values[candidate]),
            })
    return pd.DataFrame(rows)


def frequent_confusion_gaps(winner: pd.DataFrame, gaps: pd.DataFrame) -> pd.DataFrame:
    confused = winner[winner.winner != winner.generator].groupby(["generator", "winner"]).size().rename("n_confused").reset_index()
    rows = []
    for item in confused.itertuples(index=False):
        use = gaps[(gaps.generator == item.generator) & (gaps.candidate == item.winner)]
        confused_keys = winner[(winner.generator == item.generator) & (winner.winner == item.winner)][["mouse", "replicate"]]
        confused_only = use.merge(confused_keys, on=["mouse", "replicate"], validate="one_to_one")
        mouse = use.groupby("mouse").generator_minus_candidate_bits_per_trial.mean()
        lo, hi = bca(mouse.to_numpy())
        rows.append({
            "generator": item.generator, "confused_with": item.winner, "n_confused_pairs": int(item.n_confused),
            "equal_mouse_generator_minus_confused_bits_per_trial": float(mouse.mean()),
            "mean_gap_on_confused_pairs_bits_per_trial": float(confused_only.generator_minus_candidate_bits_per_trial.mean()),
            "bca95_low": lo, "bca95_high": hi,
            "definition": "positive favors generating family; two replicates averaged within mouse",
        })
    return pd.DataFrame(rows).sort_values("n_confused_pairs", ascending=False) if rows else pd.DataFrame(columns=[
        "generator", "confused_with", "n_confused_pairs", "equal_mouse_generator_minus_confused_bits_per_trial",
        "mean_gap_on_confused_pairs_bits_per_trial", "bca95_low", "bca95_high", "definition",
    ])


def parameter_recovery(parameters: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    use = parameters[
        (parameters.generator == parameters.candidate)
        & parameters.generator.isin(["power_leak_urgency", "power_ugm"])
        & parameters.parameter.isin(["leak_rate", "time_constant"])
    ].copy()
    use["error"] = use.estimate - use.generating_value
    use["absolute_error"] = use.error.abs()
    summaries = []
    for (family, parameter), group in use.groupby(["generator", "parameter"], sort=False):
        mouse = group.groupby("mouse").agg(error=("error", "mean"), absolute_error=("absolute_error", "mean"))
        bias_lo, bias_hi = bca(mouse.error.to_numpy())
        ae_lo, ae_hi = bca(mouse.absolute_error.to_numpy())
        summaries.append({
            "family": family, "parameter": parameter, "n_pairs": len(group), "n_mice": len(mouse),
            "mean_bias": float(mouse.error.mean()), "bias_bca95_low": bias_lo, "bias_bca95_high": bias_hi,
            "mean_absolute_error": float(mouse.absolute_error.mean()), "absolute_error_bca95_low": ae_lo,
            "absolute_error_bca95_high": ae_hi, "near_bound_pairs": int((group.near_bound != "").sum()),
        })
    paired = use.pivot_table(index=["generator", "mouse", "replicate"], columns="parameter", values="error").reset_index()
    tradeoff = []
    for family, group in paired.groupby("generator"):
        pearson = stats.pearsonr(group.leak_rate, group.time_constant)
        spearman = stats.spearmanr(group.leak_rate, group.time_constant)
        mouse = group.groupby("mouse")[["leak_rate", "time_constant"]].mean()
        mp = stats.pearsonr(mouse.leak_rate, mouse.time_constant)
        tradeoff.append({
            "family": family, "n_pairs": len(group), "n_mice": len(mouse),
            "pair_error_pearson_r": float(pearson.statistic), "pair_error_pearson_p_descriptive": float(pearson.pvalue),
            "pair_error_spearman_rho": float(spearman.statistic), "pair_error_spearman_p_descriptive": float(spearman.pvalue),
            "mouse_mean_error_pearson_r": float(mp.statistic), "mouse_mean_error_pearson_p_descriptive": float(mp.pvalue),
        })
    return use, pd.DataFrame(summaries), pd.DataFrame(tradeoff)


def absent_components(scores: pd.DataFrame, parameters: pd.DataFrame, winner: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for generator, absent in (("power_urgency", "leak_rate"), ("power_leak", "time_constant")):
        p = parameters[
            (parameters.generator == generator) & (parameters.candidate == "power_leak_urgency") & (parameters.parameter == absent)
        ]
        w = winner[winner.generator == generator]
        for item in p.itertuples(index=False):
            rows.append({
                "analysis": "absent_component_full_fit", "generator": generator, "mouse": item.mouse,
                "replicate": item.replicate, "parameter": absent, "value": item.estimate,
                "full_model_selected": bool(w[(w.mouse == item.mouse) & (w.replicate == item.replicate)].iloc[0].winner == "power_leak_urgency"),
            })
    for simpler in ("power_urgency", "power_leak"):
        w = winner[winner.generator == "power_leak_urgency"]
        for item in w.itertuples(index=False):
            rows.append({
                "analysis": "simpler_wins_both_component_generator", "generator": "power_leak_urgency",
                "mouse": item.mouse, "replicate": item.replicate, "parameter": simpler, "value": np.nan,
                "full_model_selected": bool(item.winner == simpler),
            })
    return pd.DataFrame(rows)


def absent_component_summary(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (analysis, generator, parameter), group in frame.groupby(["analysis", "generator", "parameter"], sort=False):
        row = {
            "analysis": analysis, "generator": generator, "parameter_or_simpler_model": parameter,
            "n_pairs": len(group), "selection_count": int(group.full_model_selected.sum()),
        }
        if analysis == "absent_component_full_fit":
            mouse = group.groupby("mouse").value.mean()
            lo, hi = bca(mouse.to_numpy())
            row.update(equal_mouse_mean_absent_value=float(mouse.mean()), bca95_low=lo, bca95_high=hi)
        rows.append(row)
    return pd.DataFrame(rows)


def profile_selection(recovery_params: pd.DataFrame, output: Path) -> dict:
    """Select one maximally displaced self-refit per both-component family and freeze its grid."""
    selections = []
    for family in ("power_leak_urgency", "power_ugm"):
        source = recovery_params[recovery_params.generator == family]
        errors = source.pivot_table(index=["generator", "mouse", "replicate"], columns="parameter", values="error").reset_index()
        estimates = source.pivot_table(index=["generator", "mouse", "replicate"], columns="parameter", values="estimate").reset_index()
        truths = source.pivot_table(index=["generator", "mouse", "replicate"], columns="parameter", values="generating_value").reset_index()
        group = errors.copy()
        leak_bounds = parameter_bounds(family)["leak_rate"]
        urgency_bounds = parameter_bounds(family)["time_constant"]
        group["normalized_error"] = np.sqrt(
            (group.leak_rate / (leak_bounds[1] - leak_bounds[0])) ** 2
            + (group.time_constant / (urgency_bounds[1] - urgency_bounds[0])) ** 2
        )
        chosen = group.sort_values(["normalized_error", "mouse", "replicate"], ascending=[False, True, True]).iloc[0]
        key = (estimates.mouse == chosen.mouse) & (estimates.replicate == chosen.replicate)
        est, truth = estimates[key].iloc[0], truths[key].iloc[0]
        def local_grid(a, b, bounds):
            pad = 0.2 * (bounds[1] - bounds[0])
            lo, hi = max(bounds[0], min(a, b) - pad), min(bounds[1], max(a, b) + pad)
            if hi <= lo:
                lo, hi = bounds
            return np.linspace(lo, hi, PROFILE_POINTS).tolist()
        selections.append({
            "family": family, "generator": family, "mouse": chosen.mouse, "replicate": int(chosen.replicate),
            "selection_rule": "largest normalized Euclidean lambda-u recovery error among 20 self-refits",
            "normalized_error": float(chosen.normalized_error),
            "generating_leak_rate": float(truth.leak_rate), "recovered_leak_rate": float(est.leak_rate),
            "generating_time_constant": float(truth.time_constant), "recovered_time_constant": float(est.time_constant),
            "leak_grid": local_grid(truth.leak_rate, est.leak_rate, leak_bounds),
            "urgency_grid": local_grid(truth.time_constant, est.time_constant, urgency_bounds),
        })
    result = {
        "profile_points_per_axis": PROFILE_POINTS,
        "n_jobs": len(selections) * PROFILE_POINTS * PROFILE_POINTS,
        "selections": selections,
    }
    (output / "profile_selection.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def plots(output: Path, confusion: pd.DataFrame, recovery_params: pd.DataFrame, tradeoff: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    image = ax.imshow(confusion.to_numpy(), cmap="Blues", vmin=0, vmax=20)
    for i in range(6):
        for j in range(6):
            ax.text(j, i, int(confusion.iloc[i, j]), ha="center", va="center", color="white" if confusion.iloc[i, j] > 10 else "black")
    ax.set_xticks(range(6), [LABELS[x] for x in FAMILY_ORDER], rotation=45, ha="right")
    ax.set_yticks(range(6), [LABELS[x] for x in FAMILY_ORDER])
    ax.set_xlabel("Recovered winner")
    ax.set_ylabel("Generating family")
    fig.colorbar(image, ax=ax, label="Synthetic test datasets")
    fig.tight_layout()
    fig.savefig(output / "model_recovery_confusion.svg")
    fig.savefig(output / "model_recovery_confusion.png", dpi=300)
    plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(7.2, 6.5))
    for row, family in enumerate(("power_leak_urgency", "power_ugm")):
        for col, parameter in enumerate(("leak_rate", "time_constant")):
            ax = axes[row, col]
            use = recovery_params[(recovery_params.generator == family) & (recovery_params.parameter == parameter)]
            ax.scatter(use.generating_value, use.estimate, s=22, alpha=.8)
            lo, hi = use.lower_bound.iloc[0], use.upper_bound.iloc[0]
            ax.plot([lo, hi], [lo, hi], "k--", lw=1)
            ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
            ax.set_xlabel("Generating value")
            ax.set_ylabel("Recovered value")
            ax.set_title(f"{LABELS[family]}: {'λ (s⁻¹)' if parameter == 'leak_rate' else 'u (s⁻¹)'}")
    fig.tight_layout()
    fig.savefig(output / "leak_urgency_parameter_recovery.svg")
    fig.savefig(output / "leak_urgency_parameter_recovery.png", dpi=300)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2))
    pair = recovery_params.pivot_table(index=["generator", "mouse", "replicate"], columns="parameter", values="error").reset_index()
    for ax, family in zip(axes, ("power_leak_urgency", "power_ugm")):
        use = pair[pair.generator == family]
        ax.axhline(0, color=".75", lw=1); ax.axvline(0, color=".75", lw=1)
        ax.scatter(use.leak_rate, use.time_constant, s=25)
        ax.set_xlabel("λ error (s⁻¹)"); ax.set_ylabel("u error (s⁻¹)")
        r = tradeoff.set_index("family").loc[family, "pair_error_pearson_r"]
        ax.set_title(f"{LABELS[family]} (r={r:.2f})")
    fig.tight_layout()
    fig.savefig(output / "leak_urgency_error_tradeoff.svg")
    fig.savefig(output / "leak_urgency_error_tradeoff.png", dpi=300)
    plt.close(fig)


def load_profiles(profile_dir: Path, selection_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    _, jobs = read_selection(selection_path)
    rows = []
    for job in jobs:
        path = profile_fit_path(profile_dir, job)
        if not path.exists():
            raise FileNotFoundError(f"missing profile fit: {path}")
        with path.open("rb") as stream:
            result = pickle.load(stream)
        for key in ("family", "mouse", "replicate", "leak_index", "urgency_index"):
            if result[key] != job[key]:
                raise ValueError(f"{path}: profile {key} mismatch")
        if not result["success"] or not np.isfinite(result["test_nll"]):
            raise ValueError(f"{path}: unsuccessful/non-finite profile")
        rows.append({
            **job, "train_nll": float(result["train_nll"]), "test_nll": float(result["test_nll"]),
            "test_bits_per_trial": float(result["test_bits_per_trial"]), "n_train": int(result["n_train"]),
            "n_test": int(result["n_test"]), "fit_seconds": float(result["fit_seconds"]),
            "dataset_content_sha256": result["dataset_content_sha256"], "path": str(path), "sha256": sha256(path),
        })
    frame = pd.DataFrame(rows)
    frame["delta_train_nll"] = frame.train_nll - frame.groupby("family").train_nll.transform("min")
    frame["delta_test_nll"] = frame.test_nll - frame.groupby("family").test_nll.transform("min")
    summary = []
    for family, group in frame.groupby("family"):
        near = group[group.delta_train_nll <= 2.0]
        summary.append({
            "family": family, "mouse": group.mouse.iloc[0], "replicate": int(group.replicate.iloc[0]),
            "n_grid_points": len(group), "n_within_2_train_nll": len(near),
            "leak_span_within_2": float(near.leak_rate.max() - near.leak_rate.min()),
            "urgency_span_within_2": float(near.time_constant.max() - near.time_constant.min()),
            "best_train_leak": float(group.loc[group.train_nll.idxmin(), "leak_rate"]),
            "best_train_urgency": float(group.loc[group.train_nll.idxmin(), "time_constant"]),
            "best_test_leak": float(group.loc[group.test_nll.idxmin(), "leak_rate"]),
            "best_test_urgency": float(group.loc[group.test_nll.idxmin(), "time_constant"]),
        })
    return frame, pd.DataFrame(summary)


def plot_profiles(output: Path, frame: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.4))
    for ax, family in zip(axes, ("power_leak_urgency", "power_ugm")):
        use = frame[frame.family == family]
        table = use.pivot(index="time_constant", columns="leak_rate", values="delta_train_nll").sort_index().sort_index(axis=1)
        image = ax.imshow(table.to_numpy(), origin="lower", aspect="auto", cmap="viridis_r",
                          extent=[table.columns.min(), table.columns.max(), table.index.min(), table.index.max()])
        if table.to_numpy().min() <= 2 <= table.to_numpy().max():
            ax.contour(table.columns, table.index, table.to_numpy(), levels=[2], colors="white", linewidths=1.2)
        ax.set_xlabel("Fixed λ (s⁻¹)"); ax.set_ylabel("Fixed u (s⁻¹)")
        ax.set_title(LABELS[family])
        fig.colorbar(image, ax=ax, label="Δ training NLL")
    fig.tight_layout()
    fig.savefig(output / "leak_urgency_profiles.svg")
    fig.savefig(output / "leak_urgency_profiles.png", dpi=300)
    plt.close(fig)


def manuscript_summary(recovery: pd.DataFrame, confusion_gaps: pd.DataFrame, param_summary: pd.DataFrame, tradeoff: pd.DataFrame, absent_summary: pd.DataFrame) -> str:
    lines = ["# Figure 5 model recovery: preliminary primary results", "", "Model recovery and parameter recovery are reported separately.", ""]
    lines.append("## Model recovery")
    for row in recovery.itertuples(index=False):
        lines.append(
            f"- {LABELS[row.generator]} was recovered in {row.n_recovered}/{row.n_pairs} synthetic test datasets "
            f"({row.equal_mouse_mean_recovery_rate:.1%}; mouse-level 95% BCa {row.bca95_low:.1%}–{row.bca95_high:.1%})."
        )
    if len(confusion_gaps):
        lines.append("")
        for row in confusion_gaps.head(5).itertuples(index=False):
            lines.append(
                f"- Frequent confusion: {LABELS[row.generator]} was labeled {LABELS[row.confused_with]} in {row.n_confused_pairs}/20 pairs; "
                f"the generating-minus-confused score gap averaged {row.equal_mouse_generator_minus_confused_bits_per_trial:.4g} bits/trial."
            )
    lines.extend(["", "## Leak and urgency parameter recovery"])
    for row in param_summary.itertuples(index=False):
        name = "λ" if row.parameter == "leak_rate" else "u"
        lines.append(
            f"- {LABELS[row.family]} {name}: mouse-averaged bias {row.mean_bias:.3g} "
            f"(95% BCa {row.bias_bca95_low:.3g}–{row.bias_bca95_high:.3g}); "
            f"mean absolute error {row.mean_absolute_error:.3g}; {row.near_bound_pairs}/20 refits near a bound."
        )
    lines.append("")
    for row in tradeoff.itertuples(index=False):
        lines.append(f"- {LABELS[row.family]} paired λ/u errors had Pearson r={row.pair_error_pearson_r:.2f} across 20 pairs; treat this as descriptive because replicates share mice.")
    lines.extend(["", "## Absent-component diagnostics"])
    for row in absent_summary.itertuples(index=False):
        if row.analysis == "absent_component_full_fit":
            lines.append(
                f"- With {row.parameter_or_simpler_model} absent under {LABELS[row.generator]}, the full model estimated it at an equal-mouse mean "
                f"{row.equal_mouse_mean_absent_value:.3g}; the full model won {row.selection_count}/{row.n_pairs} pairs."
            )
        else:
            lines.append(
                f"- For Power L+U-generated data, {LABELS[row.parameter_or_simpler_model]} won {row.selection_count}/{row.n_pairs} pairs."
            )
    lines.extend([
        "",
        "The profile-likelihood diagnostic is staged separately and must be completed before interpreting whether λ and u are independently identifiable.",
        "Conclusions are conditional on the ten observed stimulus schedules, the saved full-data parameter values, two simulated train/test pairs per mouse and family, and the registered simulation/fit settings.",
    ])
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fits", default=OUTPUT)
    parser.add_argument("--datasets", default=DATASETS)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--profile-fits", help="optional processed-data profile folder; when supplied, require and summarize every staged profile")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite {args.output}")
    args.output.mkdir(parents=True)
    root = processed_root()
    inputs = responded_only(load_inputs(root / "ddm/ddm_inputs_global_ucla_nofreeze.npz"))
    scores, parameters = load_results(inputs, root / args.fits)
    ranked, winner, confusion, rates, mouse_recovery = rank_scores(scores)
    recovery = recovery_summary(winner)
    gaps = score_gaps(scores)
    confusion_gaps = frequent_confusion_gaps(winner, gaps)
    recovery_params, param_summary, tradeoff = parameter_recovery(parameters)
    absent = absent_components(scores, parameters, winner)
    absent_summary = absent_component_summary(absent)
    profiles = profile_selection(recovery_params, args.output)
    profile_frame = profile_summary = None
    if args.profile_fits:
        profile_frame, profile_summary = load_profiles(root / args.profile_fits, args.output / "profile_selection.json")

    scores.to_csv(args.output / "per_mouse_candidate_scores.csv", index=False)
    parameters.to_csv(args.output / "fitted_parameters_long.csv", index=False)
    ranked.to_csv(args.output / "ranked_candidate_scores.csv", index=False)
    winner.to_csv(args.output / "dataset_winners.csv", index=False)
    confusion.to_csv(args.output / "recovery_confusion_counts.csv")
    rates.to_csv(args.output / "recovery_confusion_rates.csv")
    mouse_recovery.to_csv(args.output / "mouse_recovery_rates.csv", index=False)
    recovery.to_csv(args.output / "recovery_by_generating_family.csv", index=False)
    gaps.to_csv(args.output / "all_score_gaps.csv", index=False)
    confusion_gaps.to_csv(args.output / "frequent_confusion_score_gaps.csv", index=False)
    recovery_params.to_csv(args.output / "leak_urgency_parameter_recovery.csv", index=False)
    param_summary.to_csv(args.output / "leak_urgency_parameter_summary.csv", index=False)
    tradeoff.to_csv(args.output / "leak_urgency_error_tradeoff.csv", index=False)
    absent.to_csv(args.output / "absent_component_diagnostics.csv", index=False)
    absent_summary.to_csv(args.output / "absent_component_summary.csv", index=False)
    plots(args.output, confusion, recovery_params, tradeoff)
    summary_text = manuscript_summary(recovery, confusion_gaps, param_summary, tradeoff, absent_summary)
    if profile_frame is not None:
        profile_frame.to_csv(args.output / "leak_urgency_profile_grid.csv", index=False)
        profile_summary.to_csv(args.output / "leak_urgency_profile_summary.csv", index=False)
        plot_profiles(args.output, profile_frame)
        summary_text += "\n## Two-dimensional profile diagnostic\n\n"
        for row in profile_summary.itertuples(index=False):
            summary_text += (
                f"- {LABELS[row.family]}: {row.n_within_2_train_nll}/{row.n_grid_points} fixed λ-u pairs were within 2 training-NLL units of the grid optimum; "
                f"their λ span was {row.leak_span_within_2:.3g} s⁻¹ and u span was {row.urgency_span_within_2:.3g} s⁻¹.\n"
            )
    (args.output / "RESULTS_READY_SUMMARY.md").write_text(summary_text)

    manifest_path = root / args.datasets / "manifest.json"
    settings = {
        "status": "complete including lambda-by-urgency profiles" if args.profile_fits else "primary recovery complete; lambda-by-urgency profiles pending",
        "families": list(FAMILY_ORDER),
        "n_trials_original": int(len(inputs["choice"])),
        "n_mice": int(len(np.unique(inputs["subject_id"]))),
        "n_replicates": N_REPLICATES,
        "n_pairs": 120,
        "n_fits": 720,
        "fit_n_reps": N_REPS,
        "fit_seed": FIT_SEED,
        "score_seed": SCORE_SEED,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_reps": BOOTSTRAP_REPS,
        "interval_unit": "mouse; two replicates averaged within mouse",
        "rank_score": "joint conditional choice-plus-RT test NLL; displayed as -NLL/(n_test ln 2), higher is better",
        "dataset_manifest": str(manifest_path),
        "dataset_manifest_sha256": file_hash(manifest_path),
        "profile_jobs_staged": profiles["n_jobs"],
        "git_commit_at_aggregation": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "script_sha256": file_hash(Path(__file__)),
    }
    (args.output / "settings.json").write_text(json.dumps(settings, indent=2) + "\n")
    print(recovery.to_string(index=False))
    print("wrote", args.output)


if __name__ == "__main__":
    main()
