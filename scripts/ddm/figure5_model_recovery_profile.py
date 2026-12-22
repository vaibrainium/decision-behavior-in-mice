"""Fixed lambda-by-urgency profiles for selected Figure 5 recovery pairs.

Each grid job fixes ``leak_rate`` and ``time_constant`` and reoptimizes every
other parameter with the same objective, bounds, CRNs, and saved synthetic
training data as the primary recovery.  Held-out scores use the same test data
and score seed.  The selection/grid JSON is produced by
``figure5_model_recovery_results`` and is therefore an immutable input here.
"""

import argparse
import json
import pickle
import time
from pathlib import Path

import numpy as np

from config import dir_config
from scripts.ddm.figure5_model_recovery import (
    DATASETS,
    DE_TOL,
    FAMILIES,
    FIT_SEED,
    GUESS_MODEL,
    MAX_ITERATIONS,
    N_REPS,
    OUTPUT,
    SCORE_SEED,
    checkpoint_path,
    fit_path,
    load_inputs,
    load_pair,
    make_params,
    responded_only,
    select,
)
from scripts.ddm.fit_mouse_ddm import CENSOR_AT, DEVICE, MIN_RT, RESPONDED_LIKELIHOOD_PARAMS, MouseDDM, heldout_nll
from src.ddm.ddm import FixedParam


PROFILE_OUTPUT = "ddm/recovery_figure5_six_profiles_2026-12-22_v1"


def read_selection(path):
    selection = json.loads(Path(path).read_text())
    jobs = []
    for selected in selection["selections"]:
        for i, leak in enumerate(selected["leak_grid"]):
            for j, urgency in enumerate(selected["urgency_grid"]):
                jobs.append({
                    "family": selected["family"], "generator": selected["generator"],
                    "mouse": selected["mouse"], "replicate": int(selected["replicate"]),
                    "leak_index": i, "urgency_index": j,
                    "leak_rate": float(leak), "time_constant": float(urgency),
                })
    if len(jobs) != int(selection["n_jobs"]):
        raise ValueError("profile selection job count mismatch")
    return selection, jobs


def output_path(folder, job):
    return Path(folder) / "{}_{}_rep{}_li{}_ui{}.pkl".format(
        job["family"], job["mouse"], job["replicate"], job["leak_index"], job["urgency_index"]
    )


def model_with_fixed_pair(family, rig, leak, urgency):
    spec = FAMILIES[family]
    free, fixed = make_params(spec["variant"], GUESS_MODEL, front_end=spec["front_end"], ugm=spec["ugm"])
    for name, value in (("leak_rate", leak), ("time_constant", urgency)):
        if name not in free:
            raise ValueError("{} is not free in {}".format(name, family))
        del free[name]
        fixed[name] = FixedParam(float(value))
    return MouseDDM(
        free_params=free, fixed_params=fixed, device=DEVICE,
        likelihood_params=RESPONDED_LIKELIHOOD_PARAMS, seed=FIT_SEED,
        censor_at=CENSOR_AT, min_rt=MIN_RT[rig],
    )


def run_job(inputs, job, datasets_folder, primary_folder, output_folder, selection_path, force=False):
    out = output_path(output_folder, job)
    if out.exists() and not force:
        print("skip", out)
        return
    pair = {key: job[key] for key in ("mouse", "generator", "replicate")}
    synthetic, meta = load_pair(inputs, pair, datasets_folder)
    train_rows = synthetic["train"]["input_row"].astype(int)
    test_rows = synthetic["test"]["input_row"].astype(int)
    _, train_stimulus = select(inputs, train_rows)
    _, test_stimulus = select(inputs, test_rows)
    train = {key: synthetic["train"][key] for key in ("rt", "choice", "condition")}
    test = {key: synthetic["test"][key] for key in ("rt", "choice", "condition")}
    rigs = np.unique(inputs["data_source"][train_rows])
    if len(rigs) != 1:
        raise AssertionError("selected profile data span rigs")
    model = model_with_fixed_pair(job["family"], str(rigs[0]), job["leak_rate"], job["time_constant"])
    primary_job = dict(pair, candidate=job["family"])
    primary_path = fit_path(primary_folder, primary_job)
    with primary_path.open("rb") as stream:
        primary = pickle.load(stream)
    warm = np.asarray([primary["parameters"][name] for name in model.fit_keys], dtype=float)
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    ckpt = out.with_suffix(".ckpt")
    started = time.time()
    fit = model.fit(
        train, train_stimulus, labels=train["condition"], n_reps=N_REPS,
        max_iterations=MAX_ITERATIONS, l1_weight=0.0, verbose=True,
        seeds=[warm], checkpoint=ckpt, **DE_TOL
    )
    test_nll = heldout_nll(model, fit["parameters"], test, test_stimulus, N_REPS, seed=SCORE_SEED)
    result = {
        **job,
        "parameters": {key: float(value) for key, value in fit["parameters"].items()},
        "free_parameters": list(model.fit_keys),
        "train_nll": float(fit["likelihood"]), "test_nll": float(test_nll),
        "test_bits_per_trial": float(-test_nll / (len(test["choice"]) * np.log(2))),
        "n_train": len(train["choice"]), "n_test": len(test["choice"]),
        "success": bool(fit["success"]), "n_iterations": int(fit["n_iterations"]),
        "fit_seconds": float(time.time() - started), "n_reps": N_REPS,
        "fit_seed": FIT_SEED, "score_seed": SCORE_SEED,
        "dataset_content_sha256": meta["content_sha256"],
        "profile_selection": str(selection_path),
        "primary_recovery_fit": str(primary_path),
        "resumed_from_generation": fit["resumed_from_generation"],
    }
    tmp = out.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        pickle.dump(result, stream)
    tmp.replace(out)
    if ckpt.exists():
        ckpt.unlink()
    print(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", required=True)
    parser.add_argument("--datasets", default=DATASETS)
    parser.add_argument("--primary-fits", default=OUTPUT)
    parser.add_argument("--out-dir", default=PROFILE_OUTPUT)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--job-id", "--job_id", dest="job_id", type=int)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    selection, jobs = read_selection(args.selection)
    if args.list:
        print("{} profile jobs".format(len(jobs)))
        return
    if args.job_id is None:
        parser.error("--job-id is required unless --list")
    root = Path(dir_config.data.processed)
    inputs = responded_only(load_inputs(root / "ddm/ddm_inputs_global_ucla_nofreeze.npz"))
    run_job(inputs, jobs[args.job_id], root / args.datasets, root / args.primary_fits, root / args.out_dir, args.selection, args.force)


if __name__ == "__main__":
    main()
