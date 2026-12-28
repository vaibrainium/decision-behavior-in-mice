"""Reviewer-comment-2 fast-error analyses and fixed-fit simulations.

The module has deliberately separate stages so expensive simulations can run
as one mouse per Hyak job while the immutable observed analysis can run first.

Observed analysis::

    python -m scripts.ddm.fast_error_analysis observed \
      --output dissemination/fast_error_2026-12-22/v001

Winning-model simulation (one mouse, or ``--job_id 0..9``)::

    python -m scripts.ddm.fast_error_analysis simulate --job_id 0 \
      --sim-dir /mnt/data/processed/ddm/fast_error_sim_2026-12-22_v1

Each simulation contains the fitted model and a matched-random-draw diagnostic
with ``p_guess`` set to zero. Trial-level results explicitly retain the
evidence/guess branch selected before response-window mapping.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import pickle
import subprocess
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from config import dir_config
from scripts.ddm.fit_mouse_ddm import DE_TOL, MIN_RT, N_FOLDS, cv_folds, load_inputs, responded_only, select
from scripts.ddm.no_pulse_leak_comparison import trial_inventory
from scripts.ddm.primacy import make_model


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = Path(dir_config.data.processed)
DDM = PROCESSED / "ddm"
FIGURE3_INPUT = DDM / "ddm_inputs_global.npz"
JOINT_INPUT = DDM / "ddm_inputs_global_ucla_nofreeze.npz"
WINNING_FITS = DDM / "fits_joint_power_integrators"
WINNING_VARIANT = "L1U1V1Z0G1"
SZ_VARIANTS = ("L1U1V1Z0G1", "L1U1V1Z1G1")
ABS_COHERENCES = (0.09, 0.18, 0.36, 1.0)
PRIMARY_TEST_COHERENCES = (0.09, 0.18, 0.36)
BOOTSTRAP_SEED = 20261222
BOOTSTRAP_REPS = 20_000
SIMULATION_SEED = 202612220
DEFAULT_SIM_REPS = 200
SIM_BATCH_REPS = 10
NEAR_BOUND_FRACTION = 0.01


class ProductionUnpickler(pickle.Unpickler):
    """Map NumPy 2 private module names onto this environment's NumPy 1 names."""

    def find_class(self, module, name):
        if module.startswith("numpy._core"):
            module = module.replace("numpy._core", "numpy.core", 1)
        return super().find_class(module, name)


def load_bundle(path):
    try:
        return pd.read_pickle(path)
    except ModuleNotFoundError as exc:
        if not (exc.name or "").startswith("numpy._core"):
            raise
        with gzip.open(path, "rb") as stream:
            return ProductionUnpickler(stream).load()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git_commit() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
        text=True, stdout=subprocess.PIPE,
    ).stdout.strip()


def ids_hash(ids) -> str:
    text = "\n".join(sorted(map(str, ids))) + "\n"
    return hashlib.sha256(text.encode()).hexdigest()


def write_new_csv(frame: pd.DataFrame, path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite {path}")
    frame.to_csv(path, index=False)


def write_new_json(value: dict, path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite {path}")
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def exact_sign_flip(values: np.ndarray) -> float:
    """Exact two-sided sign-flip p value for the absolute equal-mouse mean."""
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if not len(values):
        return np.nan
    observed = abs(values.mean())
    signs = np.asarray(list(product((-1.0, 1.0), repeat=len(values))))
    null = np.abs((signs * values).mean(axis=1))
    return float(np.mean(null >= observed - 1e-15))


def holm(p_values: dict[float, float]) -> dict[float, float]:
    ordered = sorted(p_values, key=lambda key: p_values[key])
    adjusted = {}
    running = 0.0
    m = len(ordered)
    for rank, key in enumerate(ordered):
        running = max(running, (m - rank) * p_values[key])
        adjusted[key] = min(1.0, running)
    return adjusted


def bootstrap_interval(values: np.ndarray) -> tuple[float, float]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if not len(values):
        return np.nan, np.nan
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    means = rng.choice(values, size=(BOOTSTRAP_REPS, len(values)), replace=True).mean(axis=1)
    return tuple(np.quantile(means, [0.025, 0.975]))


def rt_cells(trials: pd.DataFrame) -> pd.DataFrame:
    use = trials[(trials.signed_coherence != 0) & trials.rt_s.between(0.3, 5.0, inclusive="both")].copy()
    use["correct"] = use.choice == (use.signed_coherence > 0).astype(int)
    result = (
        use.groupby(["mouse", "signed_coherence", "correct"], observed=True)
        .rt_s.agg([("n", "size"), ("mean_rt_s", "mean")]).reset_index()
    )
    result["abs_coherence"] = result.signed_coherence.abs()
    return result.sort_values(["mouse", "abs_coherence", "signed_coherence", "correct"]).reset_index(drop=True)


def mouse_rt_differences(cells: pd.DataFrame, minimum_per_outcome_direction: int = 1) -> pd.DataFrame:
    rows = []
    for mouse in sorted(cells.mouse.unique()):
        for absolute in ABS_COHERENCES:
            record = {
                "mouse": mouse,
                "abs_coherence": absolute,
                "minimum_per_outcome_direction": minimum_per_outcome_direction,
            }
            direction_differences = []
            eligible = True
            for direction, suffix in [(-absolute, "negative"), (absolute, "positive")]:
                direction_cells = cells[
                    (cells.mouse == mouse) & np.isclose(cells.signed_coherence, direction)
                ].set_index("correct")
                for correct, label in [(True, "correct"), (False, "error")]:
                    key_n = f"n_{label}_{suffix}"
                    key_rt = f"mean_{label}_rt_s_{suffix}"
                    if correct in direction_cells.index:
                        record[key_n] = int(direction_cells.loc[correct, "n"])
                        record[key_rt] = float(direction_cells.loc[correct, "mean_rt_s"])
                    else:
                        record[key_n], record[key_rt] = 0, np.nan
                diff = record[f"mean_error_rt_s_{suffix}"] - record[f"mean_correct_rt_s_{suffix}"]
                record[f"error_minus_correct_rt_s_{suffix}"] = diff
                direction_differences.append(diff)
                eligible &= (
                    record[f"n_correct_{suffix}"] >= minimum_per_outcome_direction
                    and record[f"n_error_{suffix}"] >= minimum_per_outcome_direction
                )
            record["eligible"] = bool(eligible and np.isfinite(direction_differences).all())
            record["error_minus_correct_rt_s"] = (
                float(np.mean(direction_differences)) if record["eligible"] else np.nan
            )
            record["n_correct_total"] = record["n_correct_negative"] + record["n_correct_positive"]
            record["n_error_total"] = record["n_error_negative"] + record["n_error_positive"]
            rows.append(record)
    return pd.DataFrame(rows)


def group_rt_results(per_mouse: pd.DataFrame, sensitivity: bool) -> tuple[pd.DataFrame, pd.DataFrame]:
    summaries, tests = [], []
    raw_p = {}
    for coherence in ABS_COHERENCES:
        values = per_mouse.loc[
            np.isclose(per_mouse.abs_coherence, coherence) & per_mouse.eligible,
            "error_minus_correct_rt_s",
        ].to_numpy()
        lo, hi = bootstrap_interval(values)
        p = exact_sign_flip(values)
        summaries.append({
            "abs_coherence": coherence,
            "sensitivity_min10_each_outcome_direction": sensitivity,
            "n_mice": len(values),
            "equal_mouse_mean_error_minus_correct_rt_s": float(np.mean(values)) if len(values) else np.nan,
            "mouse_sd_s": float(np.std(values, ddof=1)) if len(values) > 1 else np.nan,
            "bootstrap95_low_s": lo,
            "bootstrap95_high_s": hi,
        })
        raw_p[coherence] = p
    adjusted = holm({c: raw_p[c] for c in PRIMARY_TEST_COHERENCES})
    for coherence in ABS_COHERENCES:
        n = int(next(row["n_mice"] for row in summaries if row["abs_coherence"] == coherence))
        tests.append({
            "abs_coherence": coherence,
            "sensitivity_min10_each_outcome_direction": sensitivity,
            "n_mice": n,
            "test": "exact two-sided mouse sign-flip of equal-mouse mean",
            "p_raw": raw_p[coherence],
            "p_holm_9_18_36": adjusted.get(coherence, np.nan),
            "multiplicity_family": "9%, 18%, 36%" if coherence in PRIMARY_TEST_COHERENCES else "100% reported separately",
        })
    return pd.DataFrame(summaries), pd.DataFrame(tests)


def observed_command(output: Path) -> None:
    if output.exists() and any(output.iterdir()):
        raise FileExistsError(f"refusing to write into nonempty {output}")
    output.mkdir(parents=True, exist_ok=True)
    inputs = load_inputs(FIGURE3_INPUT)
    inventory = trial_inventory(inputs)
    assert len(inventory) == 14_014 and inventory.mouse.nunique() == 10
    assert inventory.rt_s.between(0.3, 5.0, inclusive="both").all()
    cells = rt_cells(inventory)
    primary = mouse_rt_differences(cells, 1)
    sensitivity = mouse_rt_differences(cells, 10)
    group_primary, tests_primary = group_rt_results(primary, False)
    group_sensitivity, tests_sensitivity = group_rt_results(sensitivity, True)
    write_new_csv(inventory, output / "observed_trial_inventory.csv")
    write_new_csv(cells, output / "observed_rt_cells.csv")
    write_new_csv(pd.concat([primary, sensitivity], ignore_index=True), output / "observed_per_mouse.csv")
    write_new_csv(pd.concat([group_primary, group_sensitivity], ignore_index=True), output / "observed_group.csv")
    write_new_csv(pd.concat([tests_primary, tests_sensitivity], ignore_index=True), output / "observed_inference.csv")
    settings = {
        "analysis": "reviewer comment 2 fast errors",
        "git_commit_at_run": git_commit(),
        "figure3_input": str(FIGURE3_INPUT),
        "figure3_input_sha256": sha256(FIGURE3_INPUT),
        "n_trials": len(inventory),
        "n_mice": inventory.mouse.nunique(),
        "sorted_trial_ids_sha256": ids_hash(inventory.trial_id),
        "selection": "choice >= 0 and sched_pulse_type == 0; exact Figure 3 control IDs",
        "response_window_s": [0.3, 5.0],
        "zero_coherence_excluded": True,
        "correct_definition": "choice == int(signed_coherence > 0)",
        "direction_averaging": "unweighted mean of -|coherence| and +|coherence| differences within mouse",
        "mouse_averaging": "equal weight",
        "primary_minimum_per_outcome_direction": 1,
        "sensitivity_minimum_per_outcome_direction": 10,
        "inference": "exact two-sided sign-flip of mouse differences; Holm across 9%, 18%, 36%; 100% separate",
        "interval": f"mouse bootstrap percentile 95%, {BOOTSTRAP_REPS} draws",
        "bootstrap_seed": BOOTSTRAP_SEED,
    }
    write_new_json(settings, output / "observed_settings.json")
    print(group_primary.to_string(index=False))
    print("\nSensitivity (>=10 correct and >=10 errors in each direction)")
    print(group_sensitivity.to_string(index=False))
    print("\nInference")
    print(pd.concat([tests_primary, tests_sensitivity], ignore_index=True).to_string(index=False))


def audit_joint_fit(
    path: Path,
    mouse: str,
    variant: str,
    expected_train_trials: int,
    expected_split: str = "all",
) -> dict:
    with path.open("rb") as stream:
        fit = pickle.load(stream)
    expected_likelihood = {
        "method": "qmle_censored", "nbins": 9,
        "rt_nllh_weight": 1.0, "include_censored": False,
    }
    assert fit["mouse"] == mouse and fit["variant"] == variant and fit["split"] == expected_split
    assert fit["n_train"] == expected_train_trials and fit["n_reps"] == 15
    assert fit["guess_model"] == "fast_only" and not fit["fixed_guess_bias"]
    assert fit["front_end"] == "power" and fit["likelihood_params"] == expected_likelihood
    assert fit["min_rt"] == MIN_RT["ucla"] or fit["min_rt"] == MIN_RT["uw"]
    return fit


def _simulate_pair(model, params: dict, stimulus, labels, n_reps: int, seed: int) -> tuple[pd.DataFrame, pd.DataFrame]:
    fitted_parts, no_guess_parts = [], []
    for start in range(0, n_reps, SIM_BATCH_REPS):
        count = min(SIM_BATCH_REPS, n_reps - start)
        batch_seed = seed + start
        fitted = model.simulate(
            stimulus, params, n_reps=count, seed=batch_seed,
            labels=labels, annotate_component=True,
        )
        no_guess_params = {**params, "p_guess": 0.0}
        no_guess = model.simulate(
            stimulus, no_guess_params, n_reps=count, seed=batch_seed,
            labels=labels, annotate_component=True,
        )
        fitted["rep"] += start
        no_guess["rep"] += start
        evidence = fitted.response_component.to_numpy() == "evidence"
        key = ["rep", "trial"]
        matched = fitted.loc[evidence, key + ["rt", "choice"]].merge(
            no_guess[key + ["rt", "choice"]], on=key, suffixes=("_fitted", "_no_guess"), validate="one_to_one",
        )
        assert np.array_equal(
            np.nan_to_num(matched.rt_fitted.to_numpy(), nan=-9),
            np.nan_to_num(matched.rt_no_guess.to_numpy(), nan=-9),
        )
        assert np.array_equal(
            np.nan_to_num(matched.choice_fitted.to_numpy(), nan=-9),
            np.nan_to_num(matched.choice_no_guess.to_numpy(), nan=-9),
        )
        fitted_parts.append(model._map_outcomes(fitted).assign(scenario="fitted"))
        no_guess_parts.append(model._map_outcomes(no_guess).assign(scenario="guess_off"))
    model.simulator.clear_cache()
    return pd.concat(fitted_parts, ignore_index=True), pd.concat(no_guess_parts, ignore_index=True)


def simulate_command(
    mouse: str | None,
    job_id: int | None,
    sim_dir: Path,
    n_reps: int,
    seed: int,
    fit_dir: Path,
    variants: list[str],
) -> None:
    inputs = responded_only(load_inputs(JOINT_INPUT))
    assert len(inputs["choice"]) == 25_493
    mice = sorted(np.unique(inputs["subject_id"]))
    jobs = [(variant, item) for variant in variants for item in mice]
    if mouse is None:
        if job_id is None or not 0 <= job_id < len(jobs):
            raise ValueError(f"use --mouse with one --variant, or --job_id 0..{len(jobs) - 1}")
        variant, mouse = jobs[job_id]
    else:
        if len(variants) != 1:
            raise ValueError("--mouse requires exactly one --variant")
        variant = variants[0]
    assert mouse in mice
    if variant not in SZ_VARIANTS:
        raise ValueError(f"unsupported fast-error variant {variant}")
    out = sim_dir / f"{mouse}_{variant}_all.pkl.gz"
    metadata_path = sim_dir / f"{mouse}_{variant}_all.json"
    if out.exists() or metadata_path.exists():
        raise FileExistsError(f"refusing to overwrite existing simulation for {mouse} in {sim_dir}")
    fit_path = fit_dir / f"{mouse}_{variant}_all.pkl"
    expected_mouse_trials = int(np.sum(inputs["subject_id"] == mouse))
    fit = audit_joint_fit(fit_path, mouse, variant, expected_mouse_trials)
    rows = np.flatnonzero((inputs["subject_id"] == mouse) & (inputs["sched_pulse_type"] == 0))
    original = load_inputs(FIGURE3_INPUT)
    original_rows = np.flatnonzero(
        (original["choice"] >= 0) & (original["subject_id"] == mouse) & (original["sched_pulse_type"] == 0)
    )
    ids = inputs["agg_code"][rows].astype(str)
    original_ids = original["agg_code"][original_rows].astype(str)
    assert np.array_equal(np.sort(ids), np.sort(original_ids))
    for key in ("choice", "rt", "signed_coherence", "condition"):
        left = pd.Series(inputs[key][rows], index=ids).sort_index().to_numpy()
        right = pd.Series(original[key][original_rows], index=original_ids).sort_index().to_numpy()
        assert np.array_equal(left, right, equal_nan=True)
    rig = np.unique(inputs["data_source"][rows]).item()
    model = make_model(variant, rig, fixed_guess_bias=False, responded=True, front_end="power")
    data, stimulus = select(inputs, rows)
    mouse_seed = int(seed + mice.index(mouse) * 10_000)
    fitted, no_guess = _simulate_pair(model, fit["parameters"], stimulus, data["condition"], n_reps, mouse_seed)
    simulated = pd.concat([fitted, no_guess], ignore_index=True)
    trial = simulated.trial.to_numpy(dtype=int)
    simulated["input_row"] = rows[trial]
    simulated["trial_id"] = ids[trial]
    simulated["mouse"] = mouse
    simulated["variant"] = variant
    simulated["signed_coherence"] = inputs["signed_coherence"][rows[trial]]
    simulated["responded"] = (simulated.choice >= 0) & simulated.rt.between(0.3, 5.0, inclusive="both")
    simulated["correct"] = np.where(
        simulated.responded & (simulated.signed_coherence != 0),
        simulated.choice.to_numpy() == (simulated.signed_coherence.to_numpy() > 0).astype(int),
        False,
    )
    simulated = simulated[[
        "mouse", "variant", "scenario", "rep", "trial", "input_row", "trial_id", "signed_coherence",
        "choice", "rt", "responded", "correct", "response_component",
    ]]
    sim_dir.mkdir(parents=True, exist_ok=True)
    simulated.to_pickle(out, compression="gzip")
    metadata = {
        "git_commit_at_run": git_commit(),
        "mouse": mouse,
        "variant": variant,
        "rig": rig,
        "n_input_control_trials": len(rows),
        "n_reps_per_scenario": n_reps,
        "scenarios": ["fitted", "guess_off"],
        "seed_base": seed,
        "mouse_seed": mouse_seed,
        "batch_reps": SIM_BATCH_REPS,
        "batch_seed_rule": "mouse_seed + zero-based first repetition in batch",
        "matched_random_draws": "fitted and guess_off rerun with the same seed; evidence outcomes asserted identical",
        "fit_path": str(fit_path),
        "fit_sha256": sha256(fit_path),
        "fit_success": bool(fit["success"]),
        "fit_parameters": fit["parameters"],
        "joint_input": str(JOINT_INPUT),
        "joint_input_sha256": sha256(JOINT_INPUT),
        "figure3_input": str(FIGURE3_INPUT),
        "figure3_input_sha256": sha256(FIGURE3_INPUT),
        "sorted_control_trial_ids_sha256": ids_hash(ids),
        "control_ids_equal_figure3": True,
        "control_choice_rt_coherence_condition_equal_figure3": True,
        "response_window_s": [0.3, 5.0],
        "minimum_rt_rule": list(MIN_RT[rig]),
        "component_definition": "guess iff pre-mapping component draw u0 < fitted p_guess; otherwise evidence (no lapse in fast_only)",
        "guess_off_definition": "p_guess=0 with all other saved parameters fixed; diagnostic, not refitted",
        "output": str(out),
        "output_rows": len(simulated),
    }
    write_new_json(metadata, metadata_path)
    print(out)
    print(json.dumps({k: metadata[k] for k in ("mouse", "n_input_control_trials", "n_reps_per_scenario", "mouse_seed", "output_rows")}, indent=2))


def bca_summary(values: np.ndarray, definition: str) -> tuple[dict, np.ndarray]:
    values = np.asarray(values, dtype=float)
    result = stats.bootstrap(
        (values,), np.mean, n_resamples=BOOTSTRAP_REPS, confidence_level=0.95,
        method="BCa", rng=np.random.default_rng(BOOTSTRAP_SEED),
    )
    distribution = np.asarray(result.bootstrap_distribution)
    mean = float(values.mean())
    sd = float(values.std(ddof=1))
    sem = sd / np.sqrt(len(values))
    critical = stats.t.ppf(0.975, len(values) - 1)
    return {
        "definition": definition,
        "n_mice": len(values),
        "mean": mean,
        "sd": sd,
        "median": float(np.median(values)),
        "bca95_low": float(result.confidence_interval.low),
        "bca95_high": float(result.confidence_interval.high),
        "percentile95_low": float(np.quantile(distribution, 0.025)),
        "percentile95_high": float(np.quantile(distribution, 0.975)),
        "paired_t95_low": mean - critical * sem,
        "paired_t95_high": mean + critical * sem,
        "cohen_dz": mean / sd if sd else np.nan,
        "bootstrap_reps": BOOTSTRAP_REPS,
        "bootstrap_seed": BOOTSTRAP_SEED,
    }, distribution


def summarize_fits_command(fits: Path, output: Path, allow_missing_full: bool = False) -> None:
    variants = list(SZ_VARIANTS)
    splits = ["cv0", "cv1", "cv2", "cv3", "cv4", "all"]
    joint = responded_only(load_inputs(JOINT_INPUT))
    mice = sorted(np.unique(joint["subject_id"]))
    assert len(joint["choice"]) == 25_493
    fold_ids = {}
    for mouse in mice:
        rows = np.flatnonzero(joint["subject_id"] == mouse)
        folds = cv_folds(joint["condition"][rows], N_FOLDS)
        fold_ids[mouse] = {"all": (joint["agg_code"][rows], np.array([], dtype=str))}
        for fold in range(N_FOLDS):
            fold_ids[mouse][f"cv{fold}"] = (
                joint["agg_code"][rows[folds != fold]], joint["agg_code"][rows[folds == fold]],
            )
    expected = [(mouse, variant, split, fits / f"{mouse}_{variant}_{split}.pkl")
                for split in splits for variant in variants for mouse in mice]
    missing = [(split, str(path)) for _, _, split, path in expected
               if not path.is_file() or path.stat().st_size == 0]
    if missing and (not allow_missing_full or any(split != "all" for split, _ in missing)):
        raise FileNotFoundError(f"missing {len(missing)}/120 fits:\n" + "\n".join(path for _, path in missing))
    records, parameters = [], []
    for mouse, variant, split, path in expected:
        if (split, str(path)) in missing:
            continue
        train_ids, test_ids = fold_ids[mouse][split]
        fit = audit_joint_fit(path, mouse, variant, len(train_ids), expected_split=split)
        assert int(fit.get("n_test", 0)) == len(test_ids), path
        assert fit["n_reps"] == 15 and fit["max_iterations"] == 1000 and fit["de_tol"] == DE_TOL, path
        assert fit["success"] and np.isfinite(fit["train_nll"]), path
        assert split == "all" or np.isfinite(fit["test_nll"]), path
        assert ("sz" in fit["free_parameters"]) == (variant == SZ_VARIANTS[1]), path
        assert variant == SZ_VARIANTS[1] or fit["parameters"].get("sz", 0) == 0, path
        record = {
            "mouse": mouse, "variant": variant, "split": split,
            "n_train": int(fit["n_train"]), "n_test": int(fit.get("n_test", 0)),
            "train_nll": float(fit["train_nll"]), "test_nll": float(fit.get("test_nll", np.nan)),
            "fit_seconds": float(fit["fit_seconds"]), "success": bool(fit["success"]),
            "n_reps": int(fit["n_reps"]), "max_iterations": int(fit["max_iterations"]),
            "front_end": fit["front_end"], "guess_model": fit["guess_model"],
            "heldout_seed": 12345, "path": str(path), "sha256": sha256(path),
            "n_iterations": fit["n_iterations"],
            "iteration_cap_reached": fit["n_iterations"] >= fit["max_iterations"],
            "reconstructed_train_ids_sha256": ids_hash(train_ids),
            "reconstructed_test_ids_sha256": ids_hash(test_ids),
        }
        records.append(record)
        if split == "all":
            for name, value in fit["parameters"].items():
                bound = {"sz": (0.0, 0.9), "p_guess": (0.0, 0.6)}.get(name)
                near_lower = near_upper = False
                if bound:
                    tolerance = NEAR_BOUND_FRACTION * (bound[1] - bound[0])
                    near_lower = value <= bound[0] + tolerance
                    near_upper = value >= bound[1] - tolerance
                parameters.append({
                    "mouse": mouse, "variant": variant, "parameter": name, "value": float(value),
                    "lower_bound": bound[0] if bound else np.nan,
                    "upper_bound": bound[1] if bound else np.nan,
                    "near_lower_bound": near_lower, "near_upper_bound": near_upper,
                    "near_bound_rule": "within 1% of range" if bound else "not audited here",
                    "path": str(path),
                })
    audit = pd.DataFrame(records)
    for (mouse, split), pair in audit[audit.split != "all"].groupby(["mouse", "split"]):
        assert len(pair) == 2 and pair.n_test.nunique() == 1, (mouse, split)
        assert pair.n_train.nunique() == 1, (mouse, split)
    cv = audit[audit.split.str.startswith("cv")].copy()
    mouse_scores = (
        cv.groupby(["mouse", "variant"], as_index=False)
        .agg(heldout_nll=("test_nll", "sum"), n_test=("n_test", "sum"))
    )
    mouse_scores["heldout_bits_per_trial"] = -mouse_scores.heldout_nll / (mouse_scores.n_test * np.log(2))
    wide = mouse_scores.pivot(index="mouse", columns="variant", values=["heldout_nll", "heldout_bits_per_trial", "n_test"])
    delta = wide["heldout_bits_per_trial"][variants[1]] - wide["heldout_bits_per_trial"][variants[0]]
    comparison = pd.DataFrame({
        "mouse": delta.index,
        "n_test": wide["n_test"][variants[0]].astype(int),
        "fixed_sz_heldout_nll": wide["heldout_nll"][variants[0]],
        "free_sz_heldout_nll": wide["heldout_nll"][variants[1]],
        "fixed_sz_heldout_bits_per_trial": wide["heldout_bits_per_trial"][variants[0]],
        "free_sz_heldout_bits_per_trial": wide["heldout_bits_per_trial"][variants[1]],
        "delta_free_sz_minus_fixed_sz_bits_per_trial": delta,
        "favors_free_sz": delta > 0,
    }).reset_index(drop=True)
    summary, distribution = bca_summary(
        delta.to_numpy(), "free-sz minus fixed-sz held-out log score in bits/trial; positive favors free sz",
    )
    summary["mice_favoring_free_sz"] = int((delta > 0).sum())
    summary["mice_tied"] = int((delta == 0).sum())
    output.mkdir(parents=True, exist_ok=True)
    write_new_csv(audit, output / "sz_fit_audit.csv")
    write_new_csv(pd.DataFrame(parameters), output / "sz_full_parameters.csv")
    write_new_csv(mouse_scores, output / "sz_heldout_scores_long.csv")
    write_new_csv(comparison, output / "sz_heldout_comparison.csv")
    write_new_csv(pd.DataFrame({"bootstrap_mean_delta_bits_per_trial": distribution}), output / "sz_bootstrap_distribution.csv.gz")
    write_new_json({
        "fit_folder": str(fits), "n_complete": len(audit), "n_expected": 120,
        "missing_full_fit_paths": [path for _, path in missing],
        "variants": variants, "splits": splits, "joint_input": str(JOINT_INPUT),
        "joint_input_sha256": sha256(JOINT_INPUT), "joint_trials_across_mice": len(joint["choice"]),
        "common_settings": {
            "responded_only": True, "front_end": "power", "guess_model": "fast_only",
            "n_reps": 15, "likelihood": {"method": "qmle_censored", "nbins": 9, "rt_nllh_weight": 1.0, "include_censored": False},
            "cv_splits": ["cv0", "cv1", "cv2", "cv3", "cv4"], "heldout_seed": 12345,
            "sz_fixed": 0.0, "sz_free_bounds": [0.0, 0.9],
            "optimizer": {"seed": 0, "max_iterations": 1000, "tol": 0.0, "atol": 1.0},
        },
        "paired_summary": summary, "git_commit_at_summary": git_commit(),
    }, output / "sz_fit_summary.json")
    print(json.dumps(summary, indent=2))


def smoke_audit_command(output: Path, fit_dir: Path, sim_dir: Path) -> None:
    rows = []
    for variant in SZ_VARIANTS:
        path = fit_dir / f"PSUIM10_{variant}_cv0.pkl"
        with path.open("rb") as stream:
            fit = pickle.load(stream)
        assert fit["mouse"] == "PSUIM10" and fit["split"] == "cv0" and fit["variant"] == variant
        assert fit["n_reps"] == 1 and fit["max_iterations"] == 1 and fit["success"]
        rows.append({
            "mouse": fit["mouse"], "variant": variant, "split": fit["split"],
            "n_train": fit["n_train"], "n_test": fit["n_test"],
            "train_nll": fit["train_nll"], "test_nll": fit["test_nll"],
            "success": fit["success"], "n_reps": fit["n_reps"],
            "max_iterations": fit["max_iterations"], "front_end": fit["front_end"],
            "guess_model": fit["guess_model"], "path": str(path), "sha256": sha256(path),
        })
    fits = pd.DataFrame(rows)
    assert fits.n_train.nunique() == fits.n_test.nunique() == 1
    sim_path = sim_dir / f"PSUIM10_{WINNING_VARIANT}_all.pkl.gz"
    meta_path = sim_dir / f"PSUIM10_{WINNING_VARIANT}_all.json"
    sim = pd.read_pickle(sim_path)
    meta = json.loads(meta_path.read_text())
    assert set(sim.response_component) == {"evidence", "guess"}
    assert set(sim.scenario) == {"fitted", "guess_off"}
    assert (sim.loc[sim.scenario == "guess_off", "response_component"] == "evidence").all()
    output.mkdir(parents=True, exist_ok=True)
    write_new_csv(fits, output / "smoke_fit_audit.csv")
    write_new_json({
        "status": "passed",
        "scope": "pipeline-only local CPU smoke tests; not used for scientific estimates",
        "fit_smoke": {
            "mouse": "PSUIM10", "fold": "cv0", "n_train_each": int(fits.n_train.iloc[0]),
            "n_test_each": int(fits.n_test.iloc[0]),
            "settings_departure_from_production": {"n_reps": 1, "max_iterations": 1},
            "verified": "both Z0 and Z1 optimized, scored the same held-out trials, and saved",
        },
        "simulation_smoke": {
            "mouse": "PSUIM10", "n_input_control_trials": meta["n_input_control_trials"],
            "n_reps_per_scenario": meta["n_reps_per_scenario"], "output_rows": len(sim),
            "settings_departure_from_production": {"n_reps": meta["n_reps_per_scenario"]},
            "verified": [
                "control IDs and observed fields equal the exact Figure 3 subset",
                "branch labels survive response-window mapping",
                "fitted and guess-off evidence trajectories are exactly paired",
            ],
            "source_path": str(sim_path), "source_metadata": str(meta_path),
        },
        "git_commit_at_audit": git_commit(),
    }, output / "smoke_test.json")
    print(fits.to_string(index=False))


def simulation_cells(frame: pd.DataFrame, branch: str) -> pd.DataFrame:
    use = frame[
        frame.responded & (frame.signed_coherence != 0)
        & frame.signed_coherence.abs().isin(ABS_COHERENCES)
    ].copy()
    if branch == "evidence":
        use = use[use.response_component == "evidence"]
    grouped = (
        use.groupby(["mouse", "variant", "scenario", "signed_coherence", "correct"], observed=True)
        .rt.agg([("n", "size"), ("mean_rt_s", "mean")]).reset_index()
        .rename(columns={"rt": "rt_s"})
    )
    grouped["branch"] = branch
    return grouped.rename(columns={"mean_rt_s": "mean_rt_s"})


def _ecdf_equal_mouse(frame: pd.DataFrame, grid: np.ndarray, coherence: float, correct: bool) -> np.ndarray:
    curves = []
    use = frame[
        frame.responded & np.isclose(frame.signed_coherence.abs(), coherence)
        & (frame.correct == correct)
    ]
    for _, mouse in use.groupby("mouse"):
        values = np.sort(mouse.rt.to_numpy(float) if "rt" in mouse else mouse.rt_s.to_numpy(float))
        if len(values):
            curves.append(np.searchsorted(values, grid, side="right") / len(values))
    return np.mean(curves, axis=0) if curves else np.full(len(grid), np.nan)


def plot_rt_distributions(observed: pd.DataFrame, model: pd.DataFrame, label: str, output: Path) -> None:
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt

    obs = observed[(observed.signed_coherence != 0)].copy()
    obs["responded"] = obs.rt_s.between(0.3, 5.0, inclusive="both")
    obs["correct"] = obs.choice == (obs.signed_coherence > 0).astype(int)
    fitted = model[(model.scenario == "fitted") & model.responded]
    grids = [np.linspace(0.3, 2.5, 350), np.linspace(0.3, 0.7, 250)]
    colors = {True: "#0072B2", False: "#D55E00"}
    fig, axes = plt.subplots(2, 4, figsize=(12.0, 5.8), layout="constrained", sharey="row")
    for col, coherence in enumerate(ABS_COHERENCES):
        for row, grid in enumerate(grids):
            ax = axes[row, col]
            for correct in (True, False):
                ax.plot(grid, _ecdf_equal_mouse(obs, grid, coherence, correct), color=colors[correct], lw=1.8,
                        ls="-", label=("Correct" if correct else "Error") + " data")
                ax.plot(grid, _ecdf_equal_mouse(fitted, grid, coherence, correct), color=colors[correct], lw=1.6,
                        ls="--", label=("Correct" if correct else "Error") + " model")
            ax.axvline(0.3, color="0.25", lw=0.8, ls=":")
            ax.set_xlim(grid[0], grid[-1])
            ax.set_ylim(0, 1)
            ax.set_title(f"|coherence| = {int(coherence * 100)}%")
            ax.set_xlabel("Response time (s)")
            if col == 0:
                ax.set_ylabel("Equal-mouse mean CDF")
    axes[0, 0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.suptitle(f"Correct and error RT distributions: data vs {label}", fontsize=11)
    stem = output / f"rt_distributions_{label.replace(' ', '_')}"
    for suffix, kwargs in [("svg", {}), ("pdf", {}), ("png", {"dpi": 300})]:
        path = stem.with_suffix(f".{suffix}")
        if path.exists():
            raise FileExistsError(f"refusing to overwrite {path}")
        fig.savefig(path, facecolor="white", **kwargs)
    plt.close(fig)


def audit_simulation_bundle(path, meta, model, observed, fit_path, variant, mouse, mouse_index, input_hashes):
    expected = {
        "mouse": mouse, "variant": variant, "fit_sha256": sha256(fit_path),
        "n_reps_per_scenario": DEFAULT_SIM_REPS, "response_window_s": [0.3, 5.0],
        "seed_base": SIMULATION_SEED, "mouse_seed": SIMULATION_SEED + mouse_index * 10_000,
        "batch_reps": SIM_BATCH_REPS, "sorted_control_trial_ids_sha256": ids_hash(observed.index),
        "n_input_control_trials": len(observed), "output_rows": len(model),
        "control_ids_equal_figure3": True, **input_hashes,
    }
    for key, value in expected.items():
        assert meta[key] == value, (path, key)
    assert model.mouse.eq(mouse).all() and model.variant.eq(variant).all(), path
    assert set(model.scenario) == {"fitted", "guess_off"}, path
    keys = ["rep", "trial_id"]
    for scenario, frame in model.groupby("scenario"):
        assert set(frame.trial_id) == set(observed.index), (path, scenario)
        assert set(frame.rep) == set(range(DEFAULT_SIM_REPS)), (path, scenario)
        assert len(frame) == DEFAULT_SIM_REPS * len(observed) and not frame.duplicated(keys).any(), path
    assert model.response_component.isin(["guess", "evidence"]).all(), path
    assert model.loc[model.scenario.eq("guess_off"), "response_component"].eq("evidence").all(), path
    responded = model.choice.ge(0) & model.rt.between(0.3, 5.0)
    np.testing.assert_array_equal(responded, model.responded)
    coherence = model.trial_id.map(observed.signed_coherence)
    np.testing.assert_allclose(coherence, model.signed_coherence, atol=1e-6, rtol=0)
    target = model.trial_id.map(observed.target_right)
    np.testing.assert_array_equal(model.correct, responded & coherence.ne(0) & model.choice.eq(target))
    evidence = model.scenario.eq("fitted") & model.response_component.eq("evidence")
    matched = model.loc[evidence, keys + ["choice", "rt", "responded"]].merge(
        model.loc[model.scenario.eq("guess_off"), keys + ["choice", "rt", "responded"]],
        on=keys, suffixes=("_fitted", "_off"), validate="one_to_one",
    )
    assert len(matched) == evidence.sum(), path
    for field in ("choice", "responded"):
        np.testing.assert_array_equal(matched[f"{field}_fitted"], matched[f"{field}_off"])
    # The floor can be represented in float32 on one branch and float64 on the other.
    np.testing.assert_allclose(matched.rt_fitted, matched.rt_off, atol=2e-8, rtol=0)
    different = matched.rt_fitted.ne(matched.rt_off) & matched.rt_fitted.notna()
    assert np.all(np.isclose(matched.loc[different, "rt_fitted"], 0.3, atol=2e-8, rtol=0)), path
    return int(different.sum())


def summarize_simulations_command(simulations: list[str], output: Path) -> None:
    observed = pd.read_csv(output / "observed_trial_inventory.csv")
    targets_path = PROCESSED / "valid_data.csv"
    targets = pd.read_csv(targets_path, usecols=["agg_code", "target", "signed_coherence", "outcome"])
    targets = targets.set_index("agg_code", verify_integrity=True).loc[observed.trial_id]
    assert targets.target.isin([-1, 1]).all()
    np.testing.assert_allclose(targets.signed_coherence, 100 * observed.signed_coherence, atol=1e-5, rtol=0)
    observed["target_right"] = targets.target.gt(0).to_numpy()
    np.testing.assert_array_equal(observed.choice.eq(observed.target_right), targets.outcome.astype(bool))
    nonzero = observed.signed_coherence.ne(0)
    np.testing.assert_array_equal(observed.loc[nonzero, "target_right"], observed.loc[nonzero, "signed_coherence"].gt(0))
    inventory = observed.set_index("trial_id", verify_integrity=True)
    assert len(inventory) == 14_014 and inventory.rt_s.between(0.3, 5.0).all()
    observed_settings = json.loads((output / "observed_settings.json").read_text())
    assert ids_hash(inventory.index) == observed_settings["sorted_trial_ids_sha256"]
    input_hashes = {"figure3_input_sha256": sha256(FIGURE3_INPUT), "joint_input_sha256": sha256(JOINT_INPUT)}
    assert input_hashes["figure3_input_sha256"] == observed_settings["figure3_input_sha256"]
    all_cells, all_mouse, branch_rows, mc_rows, response_rows = [], [], [], [], []
    settings = {}
    expected_mice = sorted(observed.mouse.unique())
    for specification in simulations:
        label, folder_text = specification.split("=", 1)
        folder = Path(folder_text)
        fit_folder, variant = {
            "winner": (WINNING_FITS, WINNING_VARIANT),
            "refit_Z0": (DDM / "fits_fast_error_sz_2026-12-22_v1", SZ_VARIANTS[0]),
            "refit_Z1": (DDM / "fits_fast_error_sz_2026-12-22_v1", SZ_VARIANTS[1]),
        }[label]
        paths, metadata, frames = [], [], []
        for i, mouse in enumerate(expected_mice):
            stem = f"{mouse}_{variant}_all"
            path = folder / f"{stem}.pkl.gz"
            meta = json.loads((folder / f"{stem}.json").read_text())
            frame = load_bundle(path)
            floor_dtype_differences = audit_simulation_bundle(
                path, meta, frame, inventory[inventory.mouse.eq(mouse)], fit_folder / f"{stem}.pkl",
                variant, mouse, i, input_hashes,
            )
            paths.append(path)
            metadata.append({**meta, "bundle_sha256": sha256(path),
                             "matched_evidence_floor_dtype_differences": floor_dtype_differences})
            frames.append(frame)
        model = pd.concat(frames, ignore_index=True)
        del frames
        settings[label] = {"folder": str(folder), "files": [str(p) for p in paths], "metadata": metadata}
        by_response = (
            model.assign(abs_coherence=model.signed_coherence.abs())
            .groupby(["mouse", "scenario", "abs_coherence"], as_index=False, observed=True)
            .responded.agg(n_draws="size", n_responses="sum")
        )
        for counts in (by_response, by_response.groupby(["mouse", "scenario"], as_index=False)[
            ["n_draws", "n_responses"]
        ].sum()):
            response_rows.append(counts.assign(model_label=label))
        for branch in ("all", "evidence"):
            cells = simulation_cells(model, branch)
            cells["model_label"] = label
            # Preserve scenario by calculating it separately (mouse_rt_differences has no scenario key).
            scenario_diffs = []
            for scenario, scenario_cells in cells.groupby("scenario"):
                d = mouse_rt_differences(scenario_cells[["mouse", "signed_coherence", "correct", "n", "mean_rt_s"]], 1)
                d["scenario"] = scenario
                scenario_diffs.append(d)
            diffs = pd.concat(scenario_diffs, ignore_index=True)
            diffs["model_label"], diffs["branch"] = label, branch
            all_cells.append(cells)
            all_mouse.append(diffs)
        fitted = model[(model.scenario == "fitted") & model.responded & (model.signed_coherence != 0)].copy()
        fitted["abs_coherence"] = fitted.signed_coherence.abs()
        branch = (
            fitted.groupby(["mouse", "signed_coherence", "abs_coherence", "correct"], observed=True)
            .response_component.agg(n_responses="size", n_guess=lambda x: int((x == "guess").sum())).reset_index()
        )
        branch["guess_fraction"] = branch.n_guess / branch.n_responses
        branch["model_label"] = label
        branch_rows.append(branch)
        n_reps = int(model.rep.max()) + 1
        blocks = np.array_split(np.arange(n_reps), min(4, n_reps))
        for block_index, reps in enumerate(blocks):
            block = model[(model.scenario == "fitted") & model.rep.isin(reps)]
            c = simulation_cells(block, "all")
            d = mouse_rt_differences(c[["mouse", "signed_coherence", "correct", "n", "mean_rt_s"]], 1)
            for coherence, group in d[d.eligible].groupby("abs_coherence"):
                mc_rows.append({
                    "model_label": label, "block": block_index, "first_rep": int(reps[0]), "last_rep": int(reps[-1]),
                    "abs_coherence": coherence, "n_mice": len(group),
                    "equal_mouse_mean_error_minus_correct_rt_s": group.error_minus_correct_rt_s.mean(),
                })
        plot_rt_distributions(observed, model, label, output)
    cells = pd.concat(all_cells, ignore_index=True)
    per_mouse = pd.concat(all_mouse, ignore_index=True)
    branches = pd.concat(branch_rows, ignore_index=True)
    mc = pd.DataFrame(mc_rows)
    group = (
        per_mouse[per_mouse.eligible]
        .groupby(["model_label", "scenario", "branch", "abs_coherence"], as_index=False)
        .error_minus_correct_rt_s.agg([("n_mice", "size"), ("equal_mouse_mean_error_minus_correct_rt_s", "mean"), ("mouse_sd_s", "std")])
    )
    branch_mouse = (
        branches.groupby(["model_label", "mouse", "abs_coherence", "correct"], as_index=False)
        .agg(
            direction_mean_guess_fraction=("guess_fraction", "mean"),
            n_responses=("n_responses", "sum"), n_guess=("n_guess", "sum"),
            n_directions=("signed_coherence", "nunique"),
        )
    )
    branch_group = (
        branch_mouse.groupby(["model_label", "abs_coherence", "correct"], as_index=False)
        .direction_mean_guess_fraction.agg([
            ("n_mice", "size"), ("equal_mouse_mean_guess_fraction", "mean"), ("mouse_sd", "std")
        ])
    )
    response = pd.concat(response_rows, ignore_index=True)
    response["n_nonresponses"] = response.n_draws - response.n_responses
    response["nonresponse_rate"] = response.n_nonresponses / response.n_draws
    response["expected_responses_per_run"] = response.n_responses / DEFAULT_SIM_REPS
    response_group = response.groupby(["model_label", "scenario", "abs_coherence"], dropna=False, as_index=False).agg(
        n_draws=("n_draws", "sum"), n_responses=("n_responses", "sum"),
        n_nonresponses=("n_nonresponses", "sum"), expected_responses_per_run=("expected_responses_per_run", "sum"),
        equal_mouse_nonresponse_rate=("nonresponse_rate", "mean"),
    )
    response_group["pooled_nonresponse_rate"] = response_group.n_nonresponses / response_group.n_draws
    observed_mouse = pd.read_csv(output / "observed_per_mouse.csv")
    paired = observed_mouse[observed_mouse.eligible][[
        "mouse", "abs_coherence", "minimum_per_outcome_direction", "error_minus_correct_rt_s",
    ]].rename(columns={"error_minus_correct_rt_s": "observed_rt_difference_s"}).merge(
        per_mouse[per_mouse.eligible][[
            "mouse", "abs_coherence", "model_label", "scenario", "branch", "error_minus_correct_rt_s",
        ]], on=["mouse", "abs_coherence"], how="inner",
    )
    paired["model_minus_observed_s"] = paired.error_minus_correct_rt_s - paired.observed_rt_difference_s
    paired["observed_faster_errors"] = paired.observed_rt_difference_s.lt(0)
    paired["model_faster_errors"] = paired.error_minus_correct_rt_s.lt(0)
    paired_group = paired.groupby([
        "model_label", "scenario", "branch", "minimum_per_outcome_direction", "abs_coherence",
    ], as_index=False).agg(
        n_mice=("mouse", "size"), observed_rt_difference_s=("observed_rt_difference_s", "mean"),
        model_rt_difference_s=("error_minus_correct_rt_s", "mean"), model_minus_observed_s=("model_minus_observed_s", "mean"),
        observed_mice_faster_errors=("observed_faster_errors", "sum"), model_mice_faster_errors=("model_faster_errors", "sum"),
    )
    write_new_csv(response, output / "simulation_response_counts_by_mouse.csv")
    write_new_csv(response_group, output / "simulation_response_counts_group.csv")
    write_new_csv(paired_group, output / "paired_rt_comparison_group.csv")
    observed_group_path = output / "observed_group.csv"
    observed_group = pd.read_csv(observed_group_path)
    observed_primary = observed_group[
        ~observed_group.sensitivity_min10_each_outcome_direction.astype(bool)
    ][["abs_coherence", "equal_mouse_mean_error_minus_correct_rt_s", "n_mice"]].rename(columns={
        "equal_mouse_mean_error_minus_correct_rt_s": "observed_error_minus_correct_rt_s",
        "n_mice": "observed_n_mice",
    })
    comparison = group.merge(observed_primary, on="abs_coherence", how="left", validate="many_to_one")
    comparison["model_minus_observed_rt_difference_s"] = (
        comparison.equal_mouse_mean_error_minus_correct_rt_s - comparison.observed_error_minus_correct_rt_s
    )
    write_new_csv(cells, output / "model_rt_cells.csv.gz")
    write_new_csv(per_mouse, output / "model_per_mouse.csv")
    write_new_csv(group, output / "model_group.csv")
    write_new_csv(comparison, output / "model_vs_observed.csv")
    write_new_csv(branches, output / "guess_branch_fraction_per_mouse_direction.csv.gz")
    write_new_csv(branch_mouse, output / "guess_branch_fraction_per_mouse.csv")
    write_new_csv(branch_group, output / "guess_branch_fraction_group.csv")
    write_new_csv(mc, output / "simulation_mc_stability.csv")
    write_new_json({
        "simulations": settings, "targets_path": str(targets_path), "targets_sha256": sha256(targets_path),
        "estimand": "error minus correct mean RT; directions averaged within mouse; mice equally weighted",
        "branches": {"all": "all responded simulations", "evidence": "response_component == evidence only"},
        "guess_off": "p_guess fixed to zero with all other full-fit parameters fixed; not refitted",
        "mc_stability": "each mouse's repetitions split into up to four contiguous fixed-seed blocks",
        "git_commit_at_summary": git_commit(),
    }, output / "simulation_summary_settings.json")
    print(group.to_string(index=False))
    print("\nGuess fractions")
    print(branch_group.to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    observed = sub.add_parser("observed")
    observed.add_argument("--output", type=Path, required=True)
    simulate = sub.add_parser("simulate")
    simulate.add_argument("--mouse")
    simulate.add_argument("--job_id", type=int)
    simulate.add_argument("--sim-dir", type=Path, required=True)
    simulate.add_argument("--n-reps", type=int, default=DEFAULT_SIM_REPS)
    simulate.add_argument("--seed", type=int, default=SIMULATION_SEED)
    simulate.add_argument("--fit-dir", type=Path, default=WINNING_FITS)
    simulate.add_argument("--variants", nargs="+", default=[WINNING_VARIANT])
    fit_summary = sub.add_parser("summarize-fits")
    fit_summary.add_argument("--fits", type=Path, required=True)
    fit_summary.add_argument("--output", type=Path, required=True)
    fit_summary.add_argument("--allow-missing-full", action="store_true",
                             help="report complete CV scores when only full-data fits are missing")
    sim_summary = sub.add_parser("summarize-simulations")
    sim_summary.add_argument("--simulation", action="append", required=True, metavar="LABEL=DIR")
    sim_summary.add_argument("--output", type=Path, required=True)
    smoke = sub.add_parser("audit-smoke")
    smoke.add_argument("--output", type=Path, required=True)
    smoke.add_argument("--fit-dir", type=Path, required=True)
    smoke.add_argument("--sim-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "observed":
        observed_command(args.output)
    elif args.command == "simulate":
        simulate_command(args.mouse, args.job_id, args.sim_dir, args.n_reps, args.seed, args.fit_dir, args.variants)
    elif args.command == "summarize-fits":
        summarize_fits_command(args.fits, args.output, args.allow_missing_full)
    elif args.command == "summarize-simulations":
        summarize_simulations_command(args.simulation, args.output)
    elif args.command == "audit-smoke":
        smoke_audit_command(args.output, args.fit_dir, args.sim_dir)


if __name__ == "__main__":
    main()
