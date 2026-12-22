"""Matched pulse-weight extensions of the Figure-5 power+leak+urgency winner.

Stages
------
``audit``
    Verify the immutable Figure-5 population, folds, saved winner settings and
    pulse-channel algebra; write a machine-readable contract.
``simulate``
    One family x mouse job. Reproduce each stored held-out score with its
    additive likelihood components, and generate matched-seed full-fit and
    out-of-fold Figure-6 summaries in Monte-Carlo blocks.
``analyze``
    Validate all 30 simulation bundles and 180 fits, then write per-mouse
    scores, parameter audits, pulse-bias checks, figures and a short summary.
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

from config import dir_config
from scripts.paper.figure6_model_data_uncertainty import SOURCE as ARCHIVED_BROWSER
from scripts.ddm.fit_mouse_ddm import (
    EVAL_SEED,
    MIN_RT,
    N_FOLDS,
    cv_folds,
    heldout_nll,
    load_inputs,
    n_pulse_times,
    responded_only,
    select,
)
from scripts.ddm.primacy import make_model, simulate_outcomes
from src.ddm.likelihood_calculator_censored import EMPTY_CELL_PENALTY


ROOT = Path(__file__).resolve().parents[2]
PROCESSED = Path(dir_config.data.processed)
DDM = PROCESSED / "ddm"
INPUT = DDM / "ddm_inputs_global_ucla_nofreeze.npz"
ARCHIVED_FITS = DDM / "fits_joint_power_integrators"
FIGURE6_TRIAL_IDS = ROOT / "dissemination/power_lu_pulse_weight_2026-12-22/v001/figure6c_trial_ids.csv"
VARIANT = "L1U1V1Z0G1"
FOLDS = tuple(f"cv{k}" for k in range(N_FOLDS))
SPLITS = (*FOLDS, "all")
FAMILIES = {
    "reference": {
        "folder": "fits_power_lu_pulse_weight_ref_2026-12-22_v1",
        "pulse_weight": False,
        "pulse_times": False,
        "label": "Reference",
    },
    "shared": {
        "folder": "fits_power_lu_pulse_weight_shared_2026-12-22_v1",
        "pulse_weight": True,
        "pulse_times": False,
        "label": "Shared pulse weight",
    },
    "timing": {
        "folder": "fits_power_lu_pulse_weight_timing_2026-12-22_v1",
        "pulse_weight": False,
        "pulse_times": True,
        "label": "Timing-specific weights",
    },
}
EXPECTED_LIKELIHOOD = {
    "method": "qmle_censored", "nbins": 9,
    "rt_nllh_weight": 1.0, "include_censored": False,
}
BIAS_SEED = 202612220
DEFAULT_BIAS_REPS = 200
DEFAULT_BLOCK_REPS = 50
BOOTSTRAP_SEED = 202612221
BOOTSTRAP_REPS = 20_000
NEAR_BOUND = 0.2


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def ids_hash(values) -> str:
    payload = "\n".join(sorted(map(str, values))) + "\n"
    return hashlib.sha256(payload.encode()).hexdigest()


def git_commit() -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, check=True,
        text=True, stdout=subprocess.PIPE,
    ).stdout.strip()


def write_json(value: dict, path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite {path}")
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def write_csv(frame: pd.DataFrame, path: Path) -> None:
    if path.exists():
        raise FileExistsError(f"refusing to overwrite {path}")
    frame.to_csv(path, index=False)


def mouse_rows(inputs: dict, mouse: str) -> np.ndarray:
    return np.flatnonzero(inputs["subject_id"] == mouse)


def split_rows(inputs: dict, mouse: str, split: str) -> tuple[np.ndarray, np.ndarray | None]:
    rows = mouse_rows(inputs, mouse)
    if split == "all":
        return rows, None
    if split not in FOLDS:
        raise ValueError(split)
    fold = cv_folds(inputs["condition"][rows], N_FOLDS)
    held = int(split[2:])
    return rows[fold != held], rows[fold == held]


def fit_path(family: str, mouse: str, split: str, archived: bool = False) -> Path:
    folder = ARCHIVED_FITS if archived else DDM / FAMILIES[family]["folder"]
    return folder / f"{mouse}_{VARIANT}_{split}.pkl"


def load_fit(path: Path, family: str, mouse: str, split: str, n_train: int) -> dict:
    with path.open("rb") as stream:
        fit = pickle.load(stream)
    expected = FAMILIES[family]
    assert fit["mouse"] == mouse and fit["split"] == split and fit["variant"] == VARIANT
    assert fit["n_train"] == n_train and fit["n_reps"] == 15
    assert fit["guess_model"] == "fast_only" and not fit["fixed_guess_bias"]
    assert fit["front_end"] == "power" and fit["likelihood_params"] == EXPECTED_LIKELIHOOD
    assert bool(fit.get("pulse_weight")) == expected["pulse_weight"]
    expected_times = n_pulse_times_cached(mouse) if expected["pulse_times"] else 0
    assert int(fit.get("n_pulse_times") or 0) == expected_times
    assert fit["success"]
    return fit


_N_TIMES: dict[str, int] = {}


def n_pulse_times_cached(mouse: str) -> int:
    if mouse not in _N_TIMES:
        inputs = responded_only(load_inputs(INPUT))
        _N_TIMES[mouse] = n_pulse_times(inputs, mouse_rows(inputs, mouse))
    return _N_TIMES[mouse]


def family_select(inputs: dict, rows: np.ndarray, family: str):
    settings = FAMILIES[family]
    times = n_pulse_times(inputs, rows) if settings["pulse_times"] else 0
    return select(
        inputs, rows, pulse_weight=settings["pulse_weight"], pulse_times=times,
    )


def family_model(fit: dict, rig: str, family: str):
    settings = FAMILIES[family]
    return make_model(
        VARIANT, rig, fixed_guess_bias=False, responded=True,
        front_end="power", pulse_weight=settings["pulse_weight"],
        n_pulse_times=int(fit.get("n_pulse_times") or 0),
    )


def recombine(stimulus, parameters: dict) -> np.ndarray:
    if not isinstance(stimulus, tuple):
        return np.asarray(stimulus)
    names = ("noise_weight", "noise_weight_2", "noise_weight_3")
    result = np.asarray(stimulus[0]).copy()
    for channel, name in zip(stimulus[1:], names):
        result += float(parameters[name]) * np.asarray(channel)
    return result


def audit_command(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    inputs = responded_only(load_inputs(INPUT))
    mice = sorted(np.unique(inputs["subject_id"]))
    assert len(inputs["rt"]) == 25_493 and len(mice) == 10
    assert int(np.sum(inputs["sched_pulse_type"] == 0)) == 14_014
    assert int(np.sum(inputs["sched_pulse_type"] != 0)) == 11_479
    inventory = []
    for mouse in mice:
        rows = mouse_rows(inputs, mouse)
        folds = cv_folds(inputs["condition"][rows], N_FOLDS)
        timing = sorted(set(np.abs(inputs["sched_pulse_type"][rows]).astype(int)) - {0})
        assert timing == list(range(1, n_pulse_times(inputs, rows) + 1))
        archived = load_fit(
            fit_path("reference", mouse, "all", archived=True),
            "reference", mouse, "all", len(rows),
        )
        direct_data, direct = select(inputs, rows)
        _, shared = select(inputs, rows, pulse_weight=True)
        _, timed = select(inputs, rows, pulse_times=len(timing))
        shared_reconstructed = recombine(shared, {"noise_weight": 1.0})
        assert np.allclose(shared_reconstructed, direct, atol=np.finfo(np.float32).eps, rtol=0)
        unit = {f"noise_weight{'' if k == 1 else '_' + str(k)}": 1.0 for k in timing}
        timed_reconstructed = recombine(timed, unit)
        assert np.allclose(timed_reconstructed, direct, atol=np.finfo(np.float32).eps, rtol=0)
        control = inputs["sched_pulse_type"][rows] == 0
        assert all(np.count_nonzero(channel[control]) == 0 for channel in shared[1:])
        assert all(np.count_nonzero(channel[control]) == 0 for channel in timed[1:])
        changed = dict(unit)
        for key in changed:
            changed[key] = 7.0
        assert np.array_equal(recombine(timed, changed)[control], direct[control])
        for stage, channel in enumerate(timed[1:], start=1):
            active = np.abs(inputs["sched_pulse_type"][rows]) == stage
            assert np.count_nonzero(channel[~active]) == 0
        assert np.array_equal(direct_data["condition"], inputs["condition"][rows])
        inventory.append({
            "mouse": mouse,
            "n_trials": len(rows),
            "n_control": int(control.sum()),
            "n_pulse": int((~control).sum()),
            "n_pulse_times": len(timing),
            "timing_groups": ",".join(map(str, timing)),
            "fold_counts": ",".join(map(str, np.bincount(folds, minlength=5))),
            "trial_ids_sha256": ids_hash(inputs["agg_code"][rows]),
            "archived_train_nll": archived["train_nll"],
            "shared_unit_max_abs_input_error": float(np.max(np.abs(shared_reconstructed - direct))),
            "timing_unit_max_abs_input_error": float(np.max(np.abs(timed_reconstructed - direct))),
        })
    # Real-fit nesting smoke: same random draws must produce exactly the same
    # response and likelihood arrays for direct, shared-unit, and timed-unit
    # representations. PSUIM10 is the smallest mouse and keeps this audit fast.
    smoke_mouse = "PSUIM10"
    rows = mouse_rows(inputs, smoke_mouse)
    rig = np.unique(inputs["data_source"][rows]).item()
    with fit_path("reference", smoke_mouse, "all", archived=True).open("rb") as stream:
        archived = pickle.load(stream)
    smoke = []
    for name, pulse_weight, times in (
        ("direct", False, 0),
        ("shared_unit", True, 0),
        ("timing_unit", False, n_pulse_times(inputs, rows)),
    ):
        model = make_model(
            VARIANT, rig, fixed_guess_bias=False, responded=True,
            front_end="power", pulse_weight=pulse_weight, n_pulse_times=times,
        )
        data, stimulus = select(inputs, rows, pulse_weight=pulse_weight, pulse_times=times)
        parameters = dict(archived["parameters"])
        if pulse_weight:
            parameters["noise_weight"] = 1.0
        for index in range(1, times + 1):
            parameters[f"noise_weight{'' if index == 1 else '_' + str(index)}"] = 1.0
        np.random.seed(EVAL_SEED)
        model.simulator.clear_cache()
        model._labels = data["condition"]
        model.precompute(*model._stimulus_shape(stimulus), n_reps=15)
        simulation = model._simulate_condition(stimulus, parameters, 15)
        assert simulation is not None
        nll = model.likelihood_calc.compute_nll(
            simulation.rt.to_numpy(), simulation.choice.to_numpy(),
            data["rt"], data["choice"], simulation.signed_coherence.to_numpy(), data["condition"],
        )
        smoke.append((name, simulation, float(nll)))
    baseline = smoke[0]
    for name, simulation, nll in smoke[1:]:
        assert np.array_equal(simulation.choice.to_numpy(), baseline[1].choice.to_numpy(), equal_nan=True)
        assert np.array_equal(simulation.rt.to_numpy(), baseline[1].rt.to_numpy(), equal_nan=True)
        assert nll == baseline[2], (name, nll, baseline[2])
    inventory_frame = pd.DataFrame(inventory)
    write_csv(inventory_frame, output / "figure5_population_audit.csv")
    contract = {
        "analysis": "matched pulse weights in Figure-5 power+leak+urgency winner",
        "git_commit_at_audit": git_commit(),
        "input": str(INPUT),
        "input_sha256": sha256(INPUT),
        "trial_ids_sha256": ids_hash(inputs["agg_code"]),
        "n_trials": 25_493,
        "n_control": 14_014,
        "n_pulse": 11_479,
        "n_mice": 10,
        "variant": VARIANT,
        "front_end": "power",
        "guess_model": "fast_only",
        "splits": list(FOLDS),
        "fold_rule": "cv_folds(condition, 5, seed=0)",
        "n_reps_fit_and_score": 15,
        "heldout_seed": EVAL_SEED,
        "likelihood": EXPECTED_LIKELIHOOD,
        "pulse_decomposition": "expected-pulse-removed motion energy plus weight times expected filtered pulse contribution, recombined before power law",
        "pulse_weight_bounds": [0.0, 20.0],
        "unit_weight_input_tolerance": "absolute float32 epsilon (maximum observed 1.1920929e-07); separate channel casts prevent bitwise trace equality",
        "unit_weight_simulated_responses_bitwise_equal_smoke": True,
        "unit_weight_likelihood_exactly_equal_smoke": True,
        "unit_weight_smoke_mouse": smoke_mouse,
        "changed_weights_control_input_bitwise_equal": True,
        "families": FAMILIES,
        "primary_estimand": "paired equal-mouse extension-minus-reference held-out bits/trial",
        "interval": f"BCa 95% bootstrap over mice, {BOOTSTRAP_REPS} resamples",
        "bootstrap_seed": BOOTSTRAP_SEED,
    }
    write_json(contract, output / "analysis_contract.json")
    print(inventory_frame.to_string(index=False))


def score_cells(calculator, data: dict, simulation: pd.DataFrame, pulse: np.ndarray) -> pd.DataFrame:
    rt_p = simulation["rt"].to_numpy()
    choice_p = simulation["choice"].to_numpy()
    cond_p = simulation["signed_coherence"].to_numpy()
    rt_d, choice_d, cond_d = (data[key] for key in ("rt", "choice", "condition"))
    records = []
    for condition in np.unique(cond_d):
        observed = cond_d == condition
        predicted = cond_p == condition
        data_counts = np.array([(choice_d[observed] == side).sum() for side in (0, 1)])
        model_counts = np.array([(choice_p[predicted] == side).sum() for side in (0, 1)])
        pulse_values = np.unique(pulse[observed])
        assert len(pulse_values) == 1
        record = {
            "condition": condition,
            "is_pulse": bool(pulse_values[0]),
            "n": int(data_counts.sum()),
            "choice_nll": 0.0,
            "rt_nll": 0.0,
            "penalty_nll": 0.0,
        }
        if model_counts.sum() == 0:
            record["penalty_nll"] = EMPTY_CELL_PENALTY * data_counts.sum()
        else:
            record["choice_nll"] = calculator._multinomial_nll(data_counts, model_counts)
            for side in (0, 1):
                observed_rt = rt_d[observed & (choice_d == side)]
                if len(observed_rt):
                    model_rt = rt_p[predicted & (choice_p == side)]
                    record["rt_nll"] += calculator.rt_nllh_weight * calculator._rt_nll(observed_rt, model_rt)
        records.append(record)
    frame = pd.DataFrame(records)
    native = calculator.compute_nll(rt_p, choice_p, rt_d, choice_d, cond_p, cond_d)
    assert np.isclose(native, frame[["choice_nll", "rt_nll", "penalty_nll"]].to_numpy().sum(), atol=1e-8)
    return frame


def exact_score(inputs: dict, family: str, mouse: str, split: str, fit: dict, test: np.ndarray) -> pd.DataFrame:
    rig = np.unique(inputs["data_source"][test]).item()
    model = family_model(fit, rig, family)
    data, stimulus = family_select(inputs, test, family)
    np.random.seed(EVAL_SEED)
    model.simulator.clear_cache()
    model._labels = data["condition"]
    model.precompute(*model._stimulus_shape(stimulus), n_reps=fit["n_reps"])
    simulation = model._simulate_condition(stimulus, fit["parameters"], fit["n_reps"])
    if simulation is None:
        raise RuntimeError(f"no held-out responses for {family}, {mouse}, {split}")
    cells = score_cells(
        model.likelihood_calc, data, simulation,
        inputs["sched_pulse_type"][test] != 0,
    )
    total = cells[["choice_nll", "rt_nll", "penalty_nll"]].to_numpy().sum()
    residual = float(fit["test_nll"] - total)
    # Saved fits were scored on the CUDA backend. A CPU audit can move a rare
    # boundary-crossing response and has shown <=0.013 NLL discrepancy; keep
    # the immutable stored score primary and expose, rather than hide, this
    # reproduction residual. The Hyak GPU smoke is expected to be tighter.
    assert abs(residual) < 0.5, (family, mouse, split, total, fit["test_nll"])
    cells["stored_test_nll"] = float(fit["test_nll"])
    cells["recomputed_test_nll"] = float(total)
    cells["reproduction_residual_nll"] = 0.0
    cells.loc[cells.index[0], "reproduction_residual_nll"] = residual
    model.simulator.clear_cache()
    return cells.assign(family=family, mouse=mouse, split=split)


def figure6_support(inputs: dict, mouse: str) -> set[int]:
    """Rows in the exact Figure 6C symmetric-trial support.

    The source trial table is a local processed artifact that is not mounted
    on Hyak.  The tracked manifest freezes its selected trial IDs so fixed-fit
    simulations use identical support on local and cluster machines.
    """
    manifest = pd.read_csv(FIGURE6_TRIAL_IDS, dtype={"trial_id": str, "mouse": str})
    expected = set(manifest.loc[manifest.mouse == mouse, "trial_id"])
    rows = np.flatnonzero(inputs["subject_id"] == mouse)
    selected = {int(row) for row in rows if str(inputs["agg_code"][row]) in expected}
    assert len(selected) == len(expected), (mouse, len(selected), len(expected))
    assert {str(inputs["agg_code"][row]) for row in selected} == expected
    return selected


def summarize_simulation(
    simulation: pd.DataFrame,
    inputs: dict,
    rows: np.ndarray,
    support: set[int],
    family: str,
    mouse: str,
    prediction: str,
    block: int,
    split: str,
) -> pd.DataFrame:
    trial = simulation["trial"].to_numpy(dtype=int)
    original = rows[trial]
    keep = np.fromiter((value in support for value in original), dtype=bool, count=len(original))
    response = simulation.loc[keep].copy()
    original = original[keep]
    responded = response.choice.to_numpy() >= 0
    response = response.loc[responded].reset_index(drop=True)
    original = original[responded]
    frame = pd.DataFrame({
        "coh": np.round(inputs["signed_coherence"][original] * 100).astype(int),
        "stage": np.abs(inputs["sched_pulse_type"][original]).astype(int),
        "direction": np.sign(inputs["sched_pulse_type"][original]).astype(int),
        "right": response.choice.to_numpy() == 1,
        "rt": response.rt.to_numpy(),
    })
    grouped = frame.groupby(["coh", "stage", "direction"], observed=True)
    result = grouped.agg(
        n_responses=("right", "size"), n_right=("right", "sum"), rt_sum_s=("rt", "sum"),
    ).reset_index()
    support_rows = np.array(sorted(support.intersection(map(int, rows))), dtype=int)
    schedule = pd.DataFrame({
        "coh": np.round(inputs["signed_coherence"][support_rows] * 100).astype(int),
        "stage": np.abs(inputs["sched_pulse_type"][support_rows]).astype(int),
        "direction": np.sign(inputs["sched_pulse_type"][support_rows]).astype(int),
    }).value_counts().rename("schedule_n").reset_index()
    result = result.merge(schedule, on=["coh", "stage", "direction"], how="outer", validate="one_to_one")
    result[["n_responses", "n_right"]] = result[["n_responses", "n_right"]].fillna(0)
    result["p_right"] = result.n_right / result.n_responses
    result["mean_rt_s"] = result.rt_sum_s / result.n_responses
    return result.assign(
        family=family, mouse=mouse, prediction=prediction,
        block=block, split=split,
    )


def simulate_blocks(
    model, params: dict, stimulus, labels: np.ndarray, inputs: dict,
    rows: np.ndarray, support: set[int], family: str, mouse: str,
    prediction: str, split: str, n_reps: int, block_reps: int,
) -> pd.DataFrame:
    if n_reps % block_reps:
        raise ValueError("n_reps must be divisible by block_reps")
    parts = []
    for block, start in enumerate(range(0, n_reps, block_reps)):
        simulation = simulate_outcomes(
            model, params, stimulus, labels, block_reps,
            BIAS_SEED + start,
        )
        parts.append(summarize_simulation(
            simulation, inputs, rows, support, family, mouse,
            prediction, block, split,
        ))
    return pd.concat(parts, ignore_index=True)


def simulate_command(job_id: int, sim_dir: Path, n_reps: int, block_reps: int) -> None:
    inputs = responded_only(load_inputs(INPUT))
    assert len(inputs["rt"]) == 25_493
    mice = sorted(np.unique(inputs["subject_id"]))
    jobs = [(family, mouse) for family in FAMILIES for mouse in mice]
    if not 0 <= job_id < len(jobs):
        raise ValueError(f"job_id must be 0..{len(jobs) - 1}")
    family, mouse = jobs[job_id]
    out = sim_dir / f"{family}_{mouse}.pkl"
    if out.exists():
        raise FileExistsError(f"refusing to overwrite {out}")
    sim_dir.mkdir(parents=True, exist_ok=True)
    support = figure6_support(inputs, mouse)
    score_parts, prediction_parts = [], []
    for split in FOLDS:
        train, test = split_rows(inputs, mouse, split)
        assert test is not None
        fit = load_fit(fit_path(family, mouse, split), family, mouse, split, len(train))
        assert fit["n_test"] == len(test)
        score_parts.append(exact_score(inputs, family, mouse, split, fit, test))
        rig = np.unique(inputs["data_source"][test]).item()
        model = family_model(fit, rig, family)
        data, stimulus = family_select(inputs, test, family)
        prediction_parts.append(simulate_blocks(
            model, fit["parameters"], stimulus, data["condition"], inputs,
            test, support, family, mouse, "out_of_fold", split,
            n_reps, block_reps,
        ))
    all_rows, _ = split_rows(inputs, mouse, "all")
    full = load_fit(fit_path(family, mouse, "all"), family, mouse, "all", len(all_rows))
    rig = np.unique(inputs["data_source"][all_rows]).item()
    model = family_model(full, rig, family)
    data, stimulus = family_select(inputs, all_rows, family)
    prediction_parts.append(simulate_blocks(
        model, full["parameters"], stimulus, data["condition"], inputs,
        all_rows, support, family, mouse, "full_fit", "all",
        n_reps, block_reps,
    ))
    bundle = {
        "metadata": {
            "family": family, "mouse": mouse, "variant": VARIANT,
            "n_reps": n_reps, "block_reps": block_reps,
            "bias_seed_rule": f"{BIAS_SEED} + block start",
            "heldout_seed": EVAL_SEED,
            "input_sha256": sha256(INPUT),
            "figure6_support_n": len(support),
            "figure6_support_ids_sha256": ids_hash(inputs["agg_code"][sorted(support)]),
            "git_commit_at_run": git_commit(),
        },
        "score_cells": pd.concat(score_parts, ignore_index=True),
        "prediction_cells": pd.concat(prediction_parts, ignore_index=True),
    }
    tmp = out.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        pickle.dump(bundle, stream)
    tmp.replace(out)
    print(out)


def smoke_command(mouse: str, output: Path) -> None:
    """Validate one full-data fit and one held-out fold for all families."""
    inputs = responded_only(load_inputs(INPUT))
    assert mouse in set(inputs["subject_id"])
    records = []
    for family in FAMILIES:
        for split in ("cv0", "all"):
            train, test = split_rows(inputs, mouse, split)
            path = fit_path(family, mouse, split)
            fit = load_fit(path, family, mouse, split, len(train))
            record = {
                "family": family, "mouse": mouse, "split": split,
                "path": str(path), "n_train": fit["n_train"],
                "train_nll": fit["train_nll"], "success": fit["success"],
                "n_iterations": fit["n_iterations"],
            }
            if test is not None:
                cells = exact_score(inputs, family, mouse, split, fit, test)
                recomputed = cells[["choice_nll", "rt_nll", "penalty_nll"]].to_numpy().sum()
                record.update(
                    n_test=fit["n_test"], stored_test_nll=fit["test_nll"],
                    recomputed_test_nll=recomputed,
                    test_nll_abs_error=abs(recomputed - fit["test_nll"]),
                )
            records.append(record)
    frame = pd.DataFrame(records)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_csv(frame, output)
    print(frame.to_string(index=False))


def bca(values: np.ndarray) -> tuple[float, float]:
    values = np.asarray(values, dtype=float)
    if np.ptp(values) == 0:
        return float(values[0]), float(values[0])
    result = stats.bootstrap(
        (values,), np.mean,
        confidence_level=0.95, n_resamples=BOOTSTRAP_REPS,
        method="BCa", rng=np.random.default_rng(BOOTSTRAP_SEED),
    )
    return float(result.confidence_interval.low), float(result.confidence_interval.high)


def observed_cells(inputs: dict, mouse: str) -> pd.DataFrame:
    support = np.array(sorted(figure6_support(inputs, mouse)), dtype=int)
    frame = pd.DataFrame({
        "mouse": mouse,
        "coh": np.round(inputs["signed_coherence"][support] * 100).astype(int),
        "stage": np.abs(inputs["sched_pulse_type"][support]).astype(int),
        "direction": np.sign(inputs["sched_pulse_type"][support]).astype(int),
        "right": inputs["choice"][support] == 1,
        "rt": inputs["rt"][support],
    })
    return frame.groupby(["mouse", "coh", "stage", "direction"], observed=True).agg(
        schedule_n=("right", "size"), n_responses=("right", "size"),
        n_right=("right", "sum"), rt_sum_s=("rt", "sum"),
    ).reset_index()


def choice_contrasts(cells: pd.DataFrame, source: str) -> pd.DataFrame:
    pulse = cells[cells.stage > 0].copy()
    group = ["family", "mouse", "prediction", "block", "coh"]
    if source == "observed":
        pulse = pulse.assign(family="observed", prediction="observed", block=-1)
    if "p_right" not in pulse:
        pulse["p_right"] = pulse.n_right / pulse.n_responses

    # Figure 6C first estimates P(right) in each timing/direction/coherence
    # cell, then collapses timing using the observed schedule counts. This is
    # intentionally not weighted by the model's number of simulated responses.
    stage_group = group + ["stage", "direction"]
    stage_cells = pulse.groupby(stage_group, observed=True).apply(
        lambda frame: pd.Series({
            "p_right": np.average(frame.p_right, weights=frame.schedule_n),
            "schedule_n": frame.schedule_n.sum(),
        }),
        include_groups=False,
    ).reset_index()
    pooled = stage_cells.groupby(group + ["direction"], observed=True).apply(
        lambda frame: pd.Series({
            "p_right": np.average(frame.p_right, weights=frame.schedule_n),
        }),
        include_groups=False,
    ).reset_index()
    wide = pooled.pivot(index=group, columns="direction", values="p_right").dropna().reset_index()
    wide["right_minus_left"] = wide[1] - wide[-1]
    wide["timing"] = "all"
    timed = stage_cells.pivot(index=group + ["stage"], columns="direction", values="p_right").dropna().reset_index()
    timed["right_minus_left"] = timed[1] - timed[-1]
    timed["timing"] = timed.stage.map({1: "early", 2: "middle", 3: "late"})
    return pd.concat([
        wide[group + ["timing", "right_minus_left"]],
        timed[group + ["timing", "right_minus_left"]],
    ], ignore_index=True)


def interval_summary(values: pd.DataFrame, value: str, by: list[str]) -> pd.DataFrame:
    rows = []
    for keys, group in values.groupby(by, dropna=False):
        keys = keys if isinstance(keys, tuple) else (keys,)
        x = group[value].to_numpy(float)
        lo, hi = bca(x)
        mean = x.mean()
        sem = x.std(ddof=1) / np.sqrt(len(x))
        critical = stats.t.ppf(0.975, len(x) - 1)
        rows.append({
            **dict(zip(by, keys)), "n_mice": len(x), "mean": mean,
            "bca95_low": lo, "bca95_high": hi,
            "paired_t95_low": mean - critical * sem,
            "paired_t95_high": mean + critical * sem,
            "mice_positive": int((x > 0).sum()),
        })
    return pd.DataFrame(rows)


def analyze_command(sim_dir: Path, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    inputs = responded_only(load_inputs(INPUT))
    mice = sorted(np.unique(inputs["subject_id"]))
    fits, score_cells_parts, prediction_parts = [], [], []
    for family in FAMILIES:
        for mouse in mice:
            bundle_path = sim_dir / f"{family}_{mouse}.pkl"
            with bundle_path.open("rb") as stream:
                bundle = pickle.load(stream)
            meta = bundle["metadata"]
            assert meta["family"] == family and meta["mouse"] == mouse
            assert meta["input_sha256"] == sha256(INPUT)
            score_cells_parts.append(bundle["score_cells"])
            prediction_parts.append(bundle["prediction_cells"])
            for split in SPLITS:
                train, test = split_rows(inputs, mouse, split)
                fit = load_fit(fit_path(family, mouse, split), family, mouse, split, len(train))
                row = {
                    "family": family, "mouse": mouse, "split": split,
                    "n_train": fit["n_train"], "n_test": fit.get("n_test"),
                    "train_nll": fit["train_nll"], "test_nll": fit.get("test_nll"),
                    "n_free": len(fit["free_parameters"]),
                }
                for name in ("noise_weight", "noise_weight_2", "noise_weight_3"):
                    row[name] = fit["parameters"].get(name, 1.0 if family == "reference" else np.nan)
                fits.append(row)
    fit_table = pd.DataFrame(fits)
    score_cells_frame = pd.concat(score_cells_parts, ignore_index=True)
    predictions = pd.concat(prediction_parts, ignore_index=True)
    cv = fit_table[fit_table.split.isin(FOLDS)].groupby(["family", "mouse"], observed=True).agg(
        heldout_nll=("test_nll", "sum"), n_test=("n_test", "sum"),
    ).reset_index()
    assert (cv.n_test == cv.groupby("mouse").n_test.transform("first")).all()
    cv["bits_per_trial"] = -cv.heldout_nll / (cv.n_test * np.log(2))
    wide = cv.pivot(index="mouse", columns="family", values="bits_per_trial").reset_index()
    wide["shared_minus_reference"] = wide.shared - wide.reference
    wide["timing_minus_reference"] = wide.timing - wide.reference
    score_summary = interval_summary(
        wide.melt(
            id_vars="mouse", value_vars=["shared_minus_reference", "timing_minus_reference"],
            var_name="contrast", value_name="difference_bits_per_trial",
        ),
        "difference_bits_per_trial", ["contrast"],
    )

    score_reproduction = score_cells_frame.groupby(
        ["family", "mouse", "split"], observed=True,
    ).agg(
        stored_test_nll=("stored_test_nll", "first"),
        recomputed_test_nll=("recomputed_test_nll", "first"),
        reproduction_residual_nll=("reproduction_residual_nll", "sum"),
    ).reset_index()
    components = score_cells_frame.groupby(["family", "mouse", "is_pulse"], observed=True)[
        ["choice_nll", "rt_nll", "penalty_nll", "n"]
    ].sum().reset_index()
    component_rows = []
    subset_n = components[components.family == "reference"].set_index(["mouse", "is_pulse"]).n
    all_n = subset_n.groupby("mouse").sum()
    for term in ("choice_nll", "rt_nll", "penalty_nll"):
        temp = components.pivot(index=["mouse", "is_pulse"], columns="family", values=term).reset_index()
        temp["n_subset"] = [subset_n.loc[(row.mouse, row.is_pulse)] for row in temp.itertuples()]
        temp["n_all"] = temp.mouse.map(all_n)
        for family in ("shared", "timing"):
            temp["family"] = family
            temp["component"] = term
            delta = -(temp[family] - temp.reference) / np.log(2)
            temp["difference_bits_on_subset_trial"] = delta / temp.n_subset
            temp["contribution_bits_per_all_trial"] = delta / temp.n_all
            component_rows.append(temp[[
                "mouse", "is_pulse", "family", "component", "n_subset", "n_all",
                "difference_bits_on_subset_trial", "contribution_bits_per_all_trial",
            ]].copy())
    component_table = pd.concat(component_rows, ignore_index=True)
    component_summary_parts = []
    for value in ("difference_bits_on_subset_trial", "contribution_bits_per_all_trial"):
        summary = interval_summary(
            component_table, value, ["family", "is_pulse", "component"],
        )
        summary["estimand"] = value
        component_summary_parts.append(summary)
    component_summary = pd.concat(component_summary_parts, ignore_index=True)

    full = fit_table[fit_table.split == "all"].copy()
    weight_long = full.melt(
        id_vars=["family", "mouse", "split"],
        value_vars=["noise_weight", "noise_weight_2", "noise_weight_3"],
        var_name="parameter", value_name="weight",
    ).dropna()
    weight_long["near_lower_bound"] = weight_long.weight <= NEAR_BOUND
    weight_long["near_upper_bound"] = weight_long.weight >= 20 - NEAR_BOUND
    fold_weights = fit_table[fit_table.split.isin(FOLDS)].melt(
        id_vars=["family", "mouse", "split"],
        value_vars=["noise_weight", "noise_weight_2", "noise_weight_3"],
        var_name="parameter", value_name="weight",
    ).dropna()
    fold_weights["near_lower_bound"] = fold_weights.weight <= NEAR_BOUND
    fold_weights["near_upper_bound"] = fold_weights.weight >= 20 - NEAR_BOUND
    fold_stability = fold_weights.groupby(["family", "mouse", "parameter"], observed=True).weight.agg(
        cv_mean="mean", cv_sd="std", cv_min="min", cv_max="max",
    ).reset_index()

    observed = pd.concat([observed_cells(inputs, mouse) for mouse in mice], ignore_index=True)
    observed_contrast = choice_contrasts(observed, "observed")
    predicted_contrast = choice_contrasts(predictions, "predicted")
    observed_key = observed_contrast[["mouse", "coh", "timing", "right_minus_left"]].rename(
        columns={"right_minus_left": "observed_contrast"},
    )
    gaps = predicted_contrast.merge(observed_key, on=["mouse", "coh", "timing"], validate="many_to_one")
    gaps["predicted_contrast"] = gaps.right_minus_left
    gaps["observed_minus_predicted"] = gaps.observed_contrast - gaps.predicted_contrast
    mouse_gap_rows = []
    for keys, group in gaps.groupby(["family", "prediction", "block", "mouse", "timing"], observed=True):
        family, prediction, block, mouse, timing = keys
        zero = group[group.coh == 0]
        mouse_gap_rows.append({
            "family": family, "prediction": prediction, "block": block,
            "mouse": mouse, "timing": timing,
            "gap_equal_coherence": group.observed_minus_predicted.mean(),
            "gap_zero_coherence": zero.observed_minus_predicted.mean() if len(zero) else np.nan,
            "n_matched_coherences": group.coh.nunique(),
        })
    mouse_gap_blocks = pd.DataFrame(mouse_gap_rows)
    mouse_gaps = mouse_gap_blocks.groupby(["family", "prediction", "mouse", "timing"], observed=True).agg(
        gap_equal_coherence=("gap_equal_coherence", "mean"),
        gap_zero_coherence=("gap_zero_coherence", "mean"),
        mc_sd_equal=("gap_equal_coherence", "std"),
        mc_sd_zero=("gap_zero_coherence", "std"),
    ).reset_index()
    gap_long = mouse_gaps.melt(
        id_vars=["family", "prediction", "mouse", "timing", "mc_sd_equal", "mc_sd_zero"],
        value_vars=["gap_equal_coherence", "gap_zero_coherence"],
        var_name="estimand", value_name="gap_probability",
    )
    gap_summary = interval_summary(
        gap_long.dropna(subset=["gap_probability"]), "gap_probability",
        ["family", "prediction", "timing", "estimand"],
    )
    gap_wide = gap_long.pivot(
        index=["mouse", "prediction", "timing", "estimand"],
        columns="family", values="gap_probability",
    ).rename(columns={
        "reference": "gap_reference", "shared": "gap_shared", "timing": "gap_timing",
    }).reset_index()
    gap_reductions = []
    for family in ("shared", "timing"):
        family_column = f"gap_{family}"
        table = gap_wide[["mouse", "prediction", "timing", "estimand", "gap_reference", family_column]].copy()
        table["family"] = family
        table["gap_reduction_probability"] = table.gap_reference - table[family_column]
        gap_reductions.append(table[[
            "mouse", "family", "prediction", "timing", "estimand", "gap_reduction_probability",
        ]])
    gap_reductions = pd.concat(gap_reductions, ignore_index=True)
    gap_reduction_summary = interval_summary(
        gap_reductions.dropna(subset=["gap_reduction_probability"]),
        "gap_reduction_probability", ["family", "prediction", "timing", "estimand"],
    )

    browser = json.loads(ARCHIVED_BROWSER.read_text())
    archived_rows = []
    for mouse in mice:
        table = pd.DataFrame(browser["families"]["power_leak_urgency"][mouse]["rows"], columns=browser["columns"])
        observed_schedule = pd.DataFrame(browser["data"][mouse]["rows"], columns=browser["columns"])[["cond", "coh", "n"]].rename(columns={"n": "schedule_n"})
        table = table.merge(observed_schedule, on=["cond", "coh"], validate="one_to_one")
        table = table[table.cond != "control"].copy()
        table["direction_name"] = table.cond.str.rsplit(n=1).str[-1]
        table["direction"] = table.direction_name.map({"left": -1, "right": 1})
        pooled = table.groupby(["coh", "direction"], observed=True).apply(
            lambda g: np.average(g.p, weights=g.schedule_n), include_groups=False,
        ).rename("p").reset_index()
        wide_archived = pooled.pivot(index="coh", columns="direction", values="p").dropna()
        for coherence, row in wide_archived.iterrows():
            archived_rows.append({"mouse": mouse, "coh": coherence, "archived_contrast": row[1] - row[-1]})
    archived = pd.DataFrame(archived_rows)
    new_reference = gaps[(gaps.family == "reference") & (gaps.prediction == "full_fit") & (gaps.timing == "all")].groupby(
        ["mouse", "coh"], observed=True
    ).predicted_contrast.mean().rename("new_contrast").reset_index()
    archive_check = archived.merge(new_reference, on=["mouse", "coh"], validate="one_to_one")
    archive_check["new_minus_archived"] = archive_check.new_contrast - archive_check.archived_contrast
    archive_mouse = archive_check.groupby("mouse", observed=True).agg(
        new_minus_archived_equal_coherence=("new_minus_archived", "mean"),
    ).reset_index()
    archive_zero = archive_check[archive_check.coh == 0][["mouse", "new_minus_archived"]].rename(
        columns={"new_minus_archived": "new_minus_archived_zero_coherence"},
    )
    archive_mouse = archive_mouse.merge(archive_zero, on="mouse", validate="one_to_one")
    archive_summary = pd.DataFrame([
        {
            "estimand": column,
            "equal_mouse_mean_new_minus_archived_pp": 100 * archive_mouse[column].mean(),
            "mouse_rmse_pp": 100 * np.sqrt(np.mean(archive_mouse[column] ** 2)),
            "max_abs_mouse_difference_pp": 100 * archive_mouse[column].abs().max(),
        }
        for column in ("new_minus_archived_equal_coherence", "new_minus_archived_zero_coherence")
    ])

    control = predictions[predictions.stage == 0].copy()
    control_cells = control.groupby(
        ["family", "mouse", "prediction", "block", "coh"], observed=True,
    ).apply(
        lambda frame: pd.Series({
            "p_right": np.average(frame.p_right, weights=frame.schedule_n),
            "mean_rt_s": np.average(frame.mean_rt_s, weights=frame.schedule_n),
        }),
        include_groups=False,
    ).reset_index()
    control_wide_p = control_cells.pivot(
        index=["mouse", "prediction", "block", "coh"], columns="family", values="p_right",
    ).reset_index()
    control_wide_rt = control_cells.pivot(
        index=["mouse", "prediction", "block", "coh"], columns="family", values="mean_rt_s",
    ).reset_index()
    control_changes = []
    for family in ("shared", "timing"):
        table = control_wide_p[["mouse", "prediction", "block", "coh", "reference", family]].rename(
            columns={"reference": "reference_p_right", family: "extension_p_right"},
        ).merge(
            control_wide_rt[["mouse", "prediction", "block", "coh", "reference", family]].rename(
                columns={"reference": "reference_rt_s", family: "extension_rt_s"},
            ),
            on=["mouse", "prediction", "block", "coh"], validate="one_to_one",
        )
        table["family"] = family
        table["choice_change_pp"] = 100 * (table.extension_p_right - table.reference_p_right)
        table["rt_change_ms"] = 1000 * (table.extension_rt_s - table.reference_rt_s)
        control_changes.append(table)
    control_changes = pd.concat(control_changes, ignore_index=True)
    control_mouse = control_changes.groupby(["family", "mouse", "prediction"], observed=True).agg(
        mean_abs_choice_change_pp=("choice_change_pp", lambda value: np.mean(np.abs(value))),
        mean_signed_choice_change_pp=("choice_change_pp", "mean"),
        mean_abs_rt_change_ms=("rt_change_ms", lambda value: np.mean(np.abs(value))),
        mean_signed_rt_change_ms=("rt_change_ms", "mean"),
    ).reset_index()
    control_summary_parts = []
    for metric in (
        "mean_abs_choice_change_pp", "mean_signed_choice_change_pp",
        "mean_abs_rt_change_ms", "mean_signed_rt_change_ms",
    ):
        table = interval_summary(control_mouse, metric, ["family", "prediction"])
        table["metric"] = metric
        control_summary_parts.append(table)
    control_summary = pd.concat(control_summary_parts, ignore_index=True)

    write_csv(fit_table, output / "fit_audit.csv")
    write_csv(cv, output / "heldout_scores_long.csv")
    write_csv(wide, output / "heldout_scores_per_mouse.csv")
    write_csv(score_summary, output / "heldout_score_summary.csv")
    write_csv(score_cells_frame, output / "heldout_likelihood_cells.csv")
    write_csv(score_reproduction, output / "heldout_score_reproduction.csv")
    write_csv(component_table, output / "heldout_score_components_per_mouse.csv")
    write_csv(component_summary, output / "heldout_score_components_summary.csv")
    write_csv(weight_long, output / "full_fit_weights.csv")
    write_csv(fold_weights, output / "fold_fit_weights.csv")
    write_csv(fold_stability, output / "weight_fold_stability.csv")
    write_csv(predictions, output / "prediction_cells_by_mc_block.csv")
    write_csv(gaps, output / "pulse_choice_gap_by_mouse_coherence_block.csv")
    write_csv(mouse_gaps, output / "pulse_choice_gap_per_mouse.csv")
    write_csv(gap_summary, output / "pulse_choice_gap_summary.csv")
    write_csv(gap_reductions, output / "pulse_choice_gap_reduction_per_mouse.csv")
    write_csv(gap_reduction_summary, output / "pulse_choice_gap_reduction_summary.csv")
    write_csv(archive_check, output / "reference_archive_reproduction.csv")
    write_csv(archive_mouse, output / "reference_archive_reproduction_per_mouse.csv")
    write_csv(archive_summary, output / "reference_archive_reproduction_summary.csv")
    write_csv(control_changes, output / "control_prediction_changes_by_coherence_block.csv")
    write_csv(control_mouse, output / "control_prediction_changes_per_mouse.csv")
    write_csv(control_summary, output / "control_prediction_changes_summary.csv")

    colors = {"reference": "#4C78A8", "shared": "#E45756", "timing": "#59A14F"}
    fig, axes = plt.subplots(
        1, 3, figsize=(12.5, 3.7),
        gridspec_kw={"width_ratios": [1.35, 1.0, 1.35]},
    )
    ax = axes[0]
    for index, contrast in enumerate(("shared_minus_reference", "timing_minus_reference")):
        values = wide.sort_values("mouse")
        x = np.arange(len(values)) + (index - 0.5) * 0.18
        family = contrast.split("_")[0]
        ax.scatter(x, values[contrast], color=colors[family], marker="o" if index == 0 else "s", label=FAMILIES[family]["label"])
    ax.axhline(0, color="0.25", lw=0.8)
    ax.set_xticks(np.arange(len(wide)), wide.sort_values("mouse").mouse, rotation=55, ha="right")
    ax.set_ylabel("Held-out change (bits/trial)")
    ax.set_title("Paired predictive score")
    ax.legend(frameon=False, fontsize=8)
    ax = axes[1]
    display_weights = weight_long[weight_long.family != "reference"].copy()
    weight_positions = {
        ("shared", "noise_weight"): (0, "Shared\n(n=10)"),
        ("timing", "noise_weight"): (1, "Early\n(n=10)"),
        ("timing", "noise_weight_2"): (2, "Middle\n(n=10)"),
        ("timing", "noise_weight_3"): (3, "Late\n(n=6)"),
    }
    for key, (x, _) in weight_positions.items():
        values = display_weights[(display_weights.family == key[0]) & (display_weights.parameter == key[1])]
        ax.scatter(np.full(len(values), x), values.weight, color=colors[key[0]], alpha=0.8)
    ax.axhline(1, color="0.25", lw=0.8, ls="--")
    ax.set_ylabel("Fitted pulse weight")
    ax.set_title("Full-data weights")
    ax.set_xticks(
        [value[0] for value in weight_positions.values()],
        [value[1] for value in weight_positions.values()],
    )
    ax.tick_params(axis="x", labelsize=8)
    ax = axes[2]
    overall = gap_summary[(gap_summary.timing == "all") & (gap_summary.estimand == "gap_equal_coherence")]
    labels, xpos = [], []
    for i, row in enumerate(overall.itertuples()):
        ax.errorbar(i, 100 * row.mean, yerr=[[100 * (row.mean - row.bca95_low)], [100 * (row.bca95_high - row.mean)]],
                    fmt="o" if row.prediction == "full_fit" else "s", color=colors[row.family], capsize=2)
        labels.append(f"{row.family}\n{row.prediction.replace('_', ' ')}")
        xpos.append(i)
    ax.axhline(0, color="0.25", lw=0.8)
    ax.set_xticks(xpos, labels, rotation=55, ha="right")
    ax.set_ylabel("Observed − predicted bias (pp)")
    ax.set_title("Pulse-choice gap")
    fig.tight_layout()
    for extension in ("svg", "pdf", "png"):
        fig.savefig(output / f"power_lu_pulse_weight_summary.{extension}", dpi=300)
    plt.close(fig)

    settings = {
        "git_commit_at_analysis": git_commit(),
        "sim_dir": str(sim_dir), "input": str(INPUT), "input_sha256": sha256(INPUT),
        "families": FAMILIES, "variant": VARIANT, "folds": list(FOLDS),
        "heldout_score": "-sum(test_nll)/(sum(n_test)*ln(2)); mouse-equal paired contrasts",
        "score_components": "additive QMLE outcome-choice, conditional-RT and empty-cell penalty terms plus an explicit saved-minus-recomputed backend residual; pulse/control classified by condition cell",
        "pulse_bias": "P(right|right pulse)-P(right|left pulse), equal matched signed coherences within mouse; timing collapsed by observed trial schedule",
        "uncertainty": f"mouse-level BCa 95%, {BOOTSTRAP_REPS} resamples; paired-t interval sensitivity",
        "bootstrap_seed": BOOTSTRAP_SEED,
        "near_bound_rule": f"weight <= {NEAR_BOUND} or >= {20-NEAR_BOUND}",
    }
    write_json(settings, output / "analysis_settings.json")
    lines = ["# Matched pulse-weight extension: results", "", "Production aggregation completed and validated.", "", "## Held-out score"]
    for row in score_summary.itertuples():
        lines.append(f"- {row.contrast}: {row.mean:.6f} bits/trial (95% BCa {row.bca95_low:.6f} to {row.bca95_high:.6f}); {row.mice_positive}/10 mice positive.")
    lines += ["", "## Pulse-choice bias gap", ""]
    for row in overall.itertuples():
        lines.append(f"- {row.family}, {row.prediction}: {100*row.mean:.2f} pp (95% BCa {100*row.bca95_low:.2f} to {100*row.bca95_high:.2f}).")
    lines += ["", "## Gap reduction versus reference", ""]
    for row in gap_reduction_summary[(gap_reduction_summary.timing == "all") & (gap_reduction_summary.estimand == "gap_equal_coherence")].itertuples():
        lines.append(f"- {row.family}, {row.prediction}: {100*row.mean:.2f} pp reduction (95% BCa {100*row.bca95_low:.2f} to {100*row.bca95_high:.2f}).")
    lines += ["", "## Full-data pulse weights", ""]
    for (family, parameter), values in weight_long[weight_long.family != "reference"].groupby(["family", "parameter"], observed=True):
        lines.append(f"- {family} {parameter}: median {values.weight.median():.3f}, range {values.weight.min():.3f}–{values.weight.max():.3f}, N={len(values)}; bound contacts {int((values.near_lower_bound | values.near_upper_bound).sum())}.")
    lines += [
        "", "## Reference archive reproduction", "",
        *[
            f"- {row.estimand}: new minus archived {row.equal_mouse_mean_new_minus_archived_pp:.3f} pp."
            for row in archive_summary.itertuples()
        ],
        "", "A weight above 1 indicates fitted amplification under this input decomposition; it does not identify the source of amplification.", "",
    ]
    summary_path = output / "RESULTS_READY.md"
    if summary_path.exists():
        raise FileExistsError(summary_path)
    summary_path.write_text("\n".join(lines))
    print(score_summary.to_string(index=False))
    print("\n", gap_summary.to_string(index=False))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    audit = sub.add_parser("audit")
    audit.add_argument("--output", type=Path, required=True)
    simulation = sub.add_parser("simulate")
    simulation.add_argument("--job_id", type=int, required=True)
    simulation.add_argument("--sim-dir", type=Path, required=True)
    simulation.add_argument("--n-reps", type=int, default=DEFAULT_BIAS_REPS)
    simulation.add_argument("--block-reps", type=int, default=DEFAULT_BLOCK_REPS)
    smoke = sub.add_parser("smoke")
    smoke.add_argument("--mouse", default="PSUIM10")
    smoke.add_argument("--output", type=Path, required=True)
    analysis = sub.add_parser("analyze")
    analysis.add_argument("--sim-dir", type=Path, required=True)
    analysis.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "audit":
        audit_command(args.output)
    elif args.command == "smoke":
        smoke_command(args.mouse, args.output)
    elif args.command == "simulate":
        simulate_command(args.job_id, args.sim_dir, args.n_reps, args.block_reps)
    else:
        analyze_command(args.sim_dir, args.output)


if __name__ == "__main__":
    main()
