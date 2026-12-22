"""Paired recovery of six prespecified Figure 5 model families.

Synthetic train/test responses are generated once on CPU and saved before any
candidate fit.  Every candidate then loads the same checksummed pair, applies
no further response filtering, and is scored on the same independent test
responses.  This extends :mod:`scripts.ddm.model_recovery` while preserving its
paired-data safeguard after the GPU reproducibility failure documented in
``.agents/reports/2026-10-28-recovery-synthetic-data-mismatch.md``.

The module has deliberately separate generation, finalization, audit, and fit
modes so dataset generation can be parallelized safely without concurrent
writes to one manifest.
"""

import argparse
import hashlib
import json
import logging
import pickle
import time
import zlib
from pathlib import Path

import numpy as np

from config import dir_config
from scripts.ddm.fit_mouse_ddm import (
    CENSOR_AT,
    DE_TOL,
    DEVICE,
    EVAL_SEED,
    MIN_RT,
    RESPONDED_LIKELIHOOD_PARAMS,
    MouseDDM,
    heldout_nll,
    load_inputs,
    make_params,
    responded_only,
    select,
)

logger = logging.getLogger(__name__)

INPUTS = "ddm/ddm_inputs_global_ucla_nofreeze.npz"
DATASETS = "ddm/recovery_datasets_figure5_six_2026-12-22_v1"
OUTPUT = "ddm/recovery_figure5_six_2026-12-22_v1"
N_REPLICATES = 2
N_REPS = 15
MAX_ITERATIONS = 1000
FIT_SEED = 42
SCORE_SEED = EVAL_SEED
GUESS_MODEL = "fast_only"
EXPECTED_TRIALS = 25493
EXPECTED_MICE = 10
AT_BOUND = 0.01

# Order is frozen because it defines dataset and fit job IDs.
FAMILY_ORDER = (
    "power_leak_urgency",
    "power_urgency",
    "power_leak",
    "leak_urgency",
    "power_ugm",
    "norm_leak",
)
FAMILIES = {
    "power_leak_urgency": {
        "folder": "fits_joint_power_integrators", "variant": "L1U1V1Z0G1", "front_end": "power", "ugm": False,
    },
    "power_urgency": {
        "folder": "fits_joint_power_integrators", "variant": "L0U1V1Z0G1", "front_end": "power", "ugm": False,
    },
    "power_leak": {
        "folder": "fits_joint_power_integrators", "variant": "L1U0V1Z0G1", "front_end": "power", "ugm": False,
    },
    "leak_urgency": {
        "folder": "fits_joint_unfreeze_integrators", "variant": "L1U1V1Z0G1", "front_end": None, "ugm": False,
    },
    "power_ugm": {
        "folder": "fits_joint_power_ugm", "variant": "L1U1V1Z0G1", "front_end": "power", "ugm": True,
    },
    "norm_leak": {
        "folder": "fits_joint_norm_integrators", "variant": "L1U0V1Z0G1", "front_end": "norm", "ugm": False,
    },
}


def stable_seed(*parts):
    """Unsigned 32-bit seed, stable across Python versions and processes."""
    return zlib.crc32("|".join(map(str, parts)).encode("utf8")) & 0xFFFFFFFF


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def array_digest(**arrays):
    """Content checksum independent of npz zip metadata."""
    h = hashlib.sha256()
    for key in sorted(arrays):
        value = np.ascontiguousarray(arrays[key])
        h.update(key.encode("utf8") + b"\0")
        h.update(str(value.dtype).encode("ascii") + b"\0")
        h.update(np.asarray(value.shape, dtype=np.int64).tobytes())
        h.update(value.tobytes())
    return h.hexdigest()


def ids_digest(ids):
    return hashlib.sha256(("\n".join(map(str, ids)) + "\n").encode("utf8")).hexdigest()


def processed_root():
    return Path(dir_config.data.processed)


def family_fit_path(root, family, mouse):
    spec = FAMILIES[family]
    return Path(root) / "ddm" / spec["folder"] / "{}_{}_all.pkl".format(mouse, spec["variant"])


def load_fit(root, family, mouse, audit=True):
    path = family_fit_path(root, family, mouse)
    with path.open("rb") as stream:
        fit = pickle.load(stream)
    if audit:
        spec = FAMILIES[family]
        expected = {
            "mouse": mouse,
            "variant": spec["variant"],
            "split": "all",
            "guess_model": GUESS_MODEL,
            "front_end": spec["front_end"],
        }
        for key, value in expected.items():
            if fit.get(key) != value:
                raise ValueError("{}: {}={!r}, expected {!r}".format(path, key, fit.get(key), value))
        if bool(fit.get("ugm", False)) != spec["ugm"]:
            raise ValueError("{}: ugm mismatch".format(path))
        if fit.get("likelihood_params") != RESPONDED_LIKELIHOOD_PARAMS:
            raise ValueError("{}: likelihood settings mismatch".format(path))
        if float(fit.get("censor_at")) != CENSOR_AT or tuple(fit.get("min_rt")) != tuple(MIN_RT["ucla" if mouse.startswith("PSUIM") else "uw"]):
            raise ValueError("{}: response mapping mismatch".format(path))
        if int(fit.get("n_reps")) != N_REPS:
            raise ValueError("{}: n_reps mismatch".format(path))
    return fit


def make_model(family, rig, seed=FIT_SEED):
    spec = FAMILIES[family]
    free, fixed = make_params(
        spec["variant"],
        GUESS_MODEL,
        front_end=spec["front_end"],
        ugm=spec["ugm"],
    )
    return MouseDDM(
        free_params=free,
        fixed_params=fixed,
        device=DEVICE,
        likelihood_params=RESPONDED_LIKELIHOOD_PARAMS,
        seed=seed,
        censor_at=CENSOR_AT,
        min_rt=MIN_RT[rig],
    )


def mice(inputs):
    result = sorted(map(str, np.unique(inputs["subject_id"])))
    if len(result) != EXPECTED_MICE:
        raise ValueError("expected {} mice, found {}".format(EXPECTED_MICE, len(result)))
    return result


def dataset_grid(inputs):
    return [
        {"mouse": mouse, "generator": generator, "replicate": replicate}
        for replicate in range(N_REPLICATES)
        for generator in FAMILY_ORDER
        for mouse in mice(inputs)
    ]


def fit_grid(inputs):
    return [dict(pair, candidate=candidate) for pair in dataset_grid(inputs) for candidate in FAMILY_ORDER]


def dataset_path(folder, pair):
    return Path(folder) / "{}_gen-{}_rep{}.npz".format(pair["mouse"], pair["generator"], pair["replicate"])


def dataset_meta_path(folder, pair):
    return dataset_path(folder, pair).with_suffix(".json")


def fit_path(folder, job):
    return Path(folder) / "{}_gen-{}_fit-{}_rep{}.pkl".format(
        job["mouse"], job["generator"], job["candidate"], job["replicate"]
    )


def checkpoint_path(folder, job):
    return fit_path(folder, job).with_suffix(".ckpt")


def simulate_once(model, parameters, stimulus, condition, seed):
    sim = model._map_outcomes(model.simulate(stimulus, parameters, n_reps=1, seed=seed, labels=condition))
    if len(sim) != len(condition):
        raise RuntimeError("outcome mapping dropped trials before the shared eligibility mask")
    sim = sim.sort_values("trial")
    return sim["rt"].to_numpy(float), sim["choice"].to_numpy(int)


def eligible_payload(rt, choice, condition, rows, trial_ids):
    keep = choice >= 0
    payload = {
        "rt": np.asarray(rt[keep], dtype=np.float64),
        "choice": np.asarray(choice[keep], dtype=np.int16),
        "condition": np.asarray(condition[keep]),
        "input_row": np.asarray(rows[keep], dtype=np.int64),
        "trial_id": np.asarray(trial_ids[keep], dtype=str),
    }
    if not (len(payload["rt"]) == len(payload["choice"]) == len(payload["input_row"])):
        raise AssertionError("eligible arrays differ in length")
    if len(set(payload["trial_id"].tolist())) != len(payload["trial_id"]):
        raise AssertionError("trial IDs are not unique within a synthetic dataset")
    return payload, int((~keep).sum())


def generate_pair(inputs, pair, root, folder, force=False):
    if DEVICE.type != "cpu":
        raise RuntimeError("dataset generation must run on CPU; do not use --nv")
    path = dataset_path(folder, pair)
    sidecar = dataset_meta_path(folder, pair)
    if path.exists() and sidecar.exists() and not force:
        logger.info("skip existing %s", path)
        return json.loads(sidecar.read_text())
    mouse = pair["mouse"]
    rows = np.flatnonzero(inputs["subject_id"].astype(str) == mouse)
    data, stimulus = select(inputs, rows)
    trial_ids = inputs["agg_code"][rows].astype(str)
    if not np.array_equal(data["condition"], inputs["condition"][rows]):
        raise AssertionError("selected conditions do not preserve input rows")
    rig_values = np.unique(inputs["data_source"][rows])
    if len(rig_values) != 1:
        raise AssertionError("mouse spans multiple rigs")
    rig = str(rig_values[0])
    fit = load_fit(root, pair["generator"], mouse)
    model = make_model(pair["generator"], rig)
    base = stable_seed("figure5-six-recovery", mouse, pair["generator"], pair["replicate"])
    train_seed, test_seed = base, (base + 1) & 0xFFFFFFFF
    train_rt, train_choice = simulate_once(model, fit["parameters"], stimulus, data["condition"], train_seed)
    test_rt, test_choice = simulate_once(model, fit["parameters"], stimulus, data["condition"], test_seed)
    train, n_train_ineligible = eligible_payload(train_rt, train_choice, data["condition"], rows, trial_ids)
    test, n_test_ineligible = eligible_payload(test_rt, test_choice, data["condition"], rows, trial_ids)
    arrays = {}
    for part, payload in (("train", train), ("test", test)):
        arrays.update({"{}_{}".format(part, key): value for key, value in payload.items()})
    Path(folder).mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(str(tmp), **arrays)
    tmp.replace(path)
    meta = {
        **pair,
        "file": path.name,
        "file_sha256": sha256(path),
        "content_sha256": array_digest(**arrays),
        "original_n": int(len(rows)),
        "original_trial_ids_sha256": ids_digest(trial_ids),
        "n_train": int(len(train["choice"])),
        "n_test": int(len(test["choice"])),
        "n_train_ineligible": n_train_ineligible,
        "n_test_ineligible": n_test_ineligible,
        "train_trial_ids_sha256": ids_digest(train["trial_id"]),
        "test_trial_ids_sha256": ids_digest(test["trial_id"]),
        "generation_seed_train": int(train_seed),
        "generation_seed_test": int(test_seed),
        "fit_seed": FIT_SEED,
        "score_seed": SCORE_SEED,
        "device": DEVICE.type,
        "source_fit": str(family_fit_path(root, pair["generator"], mouse)),
    }
    temp_meta = sidecar.with_suffix(".tmp.json")
    temp_meta.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n")
    temp_meta.replace(sidecar)
    model.simulator.clear_cache()
    logger.info("wrote %s (%d train, %d test)", path, meta["n_train"], meta["n_test"])
    return meta


def finalize_datasets(inputs, folder):
    expected = dataset_grid(inputs)
    entries = {}
    for pair in expected:
        path, sidecar = dataset_path(folder, pair), dataset_meta_path(folder, pair)
        if not path.exists() or not sidecar.exists():
            raise FileNotFoundError("missing pair or sidecar: {}".format(path))
        meta = json.loads(sidecar.read_text())
        if sha256(path) != meta["file_sha256"]:
            raise ValueError("{} file checksum mismatch".format(path))
        with np.load(str(path)) as archive:
            arrays = {key: archive[key] for key in archive.files}
        if array_digest(**arrays) != meta["content_sha256"]:
            raise ValueError("{} content checksum mismatch".format(path))
        entries[path.name] = meta
    manifest = {
        "schema_version": 1,
        "inputs": INPUTS,
        "n_original_trials": int(len(inputs["choice"])),
        "n_mice": len(mice(inputs)),
        "families": list(FAMILY_ORDER),
        "n_replicates": N_REPLICATES,
        "n_pairs": len(entries),
        "eligibility": "choice >= 0 after response-window mapping, applied independently once to train and test",
        "entries": entries,
    }
    target = Path(folder) / "manifest.json"
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    tmp.replace(target)
    logger.info("finalized %s with %d pairs", target, len(entries))
    return manifest


def load_pair(inputs, pair, folder):
    manifest_path = Path(folder) / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    path = dataset_path(folder, pair)
    meta = manifest["entries"][path.name]
    if sha256(path) != meta["file_sha256"]:
        raise ValueError("{} file checksum mismatch".format(path))
    with np.load(str(path)) as archive:
        arrays = {key: archive[key] for key in archive.files}
    if array_digest(**arrays) != meta["content_sha256"]:
        raise ValueError("{} content checksum mismatch".format(path))
    result = {}
    for part in ("train", "test"):
        result[part] = {key: arrays["{}_{}".format(part, key)] for key in ("rt", "choice", "condition", "input_row", "trial_id")}
        rows = result[part]["input_row"]
        if not np.array_equal(inputs["agg_code"][rows].astype(str), result[part]["trial_id"].astype(str)):
            raise ValueError("{} {} trial IDs do not match source inputs".format(path, part))
        if not np.array_equal(inputs["condition"][rows], result[part]["condition"]):
            raise ValueError("{} {} conditions do not match source inputs".format(path, part))
        if np.any(result[part]["choice"] < 0):
            raise ValueError("{} {} contains responses that should have been excluded once".format(path, part))
    return result, meta


def run_fit(inputs, job, root, datasets_folder, output_folder, force=False):
    out = fit_path(output_folder, job)
    if out.exists() and not force:
        logger.info("skip existing %s", out)
        return None
    pair = {key: job[key] for key in ("mouse", "generator", "replicate")}
    synthetic, dataset_meta = load_pair(inputs, pair, datasets_folder)
    mouse = job["mouse"]
    mouse_rows = np.flatnonzero(inputs["subject_id"].astype(str) == mouse)
    rigs = np.unique(inputs["data_source"][mouse_rows])
    if len(rigs) != 1:
        raise AssertionError("mouse spans multiple rigs")
    rig = str(rigs[0])
    model = make_model(job["candidate"], rig)
    train_rows = synthetic["train"]["input_row"].astype(int)
    test_rows = synthetic["test"]["input_row"].astype(int)
    train_data, train_stimulus = select(inputs, train_rows)
    test_data, test_stimulus = select(inputs, test_rows)
    for part, selected in (("train", train_data), ("test", test_data)):
        saved = synthetic[part]
        if not np.array_equal(selected["condition"], saved["condition"]):
            raise AssertionError("{} condition mismatch after candidate selection".format(part))
    train_data = {key: synthetic["train"][key] for key in ("rt", "choice", "condition")}
    test_data = {key: synthetic["test"][key] for key in ("rt", "choice", "condition")}
    candidate_fit = load_fit(root, job["candidate"], mouse)
    warm = np.asarray([candidate_fit["parameters"][key] for key in model.fit_keys], dtype=float)
    ckpt = checkpoint_path(output_folder, job)
    Path(output_folder).mkdir(parents=True, exist_ok=True)
    started = time.time()
    fit = model.fit(
        data=train_data,
        stimulus=train_stimulus,
        labels=train_data["condition"],
        n_reps=N_REPS,
        max_iterations=MAX_ITERATIONS,
        l1_weight=0.0,
        verbose=True,
        seeds=[warm],
        checkpoint=ckpt,
        **DE_TOL
    )
    true_parameters = load_fit(root, job["generator"], mouse)["parameters"]
    truth_train_nll = truth_test_nll = None
    if job["candidate"] == job["generator"]:
        # fit() leaves the training CRNs cached.  Evaluate the generating
        # parameters before heldout_nll replaces that cache with test draws.
        truth_train_nll = float(model._objective_function(
            np.asarray([true_parameters[key] for key in model.fit_keys]), train_data, train_stimulus, N_REPS
        ))
    test_nll = heldout_nll(model, fit["parameters"], test_data, test_stimulus, N_REPS, seed=SCORE_SEED)
    if job["candidate"] == job["generator"]:
        truth_test_nll = heldout_nll(model, true_parameters, test_data, test_stimulus, N_REPS, seed=SCORE_SEED)
    result = {
        **job,
        "variant": FAMILIES[job["candidate"]]["variant"],
        "front_end": FAMILIES[job["candidate"]]["front_end"],
        "ugm": FAMILIES[job["candidate"]]["ugm"],
        "rig": rig,
        "parameters": {key: float(value) for key, value in fit["parameters"].items()},
        "true_parameters": {key: float(value) for key, value in true_parameters.items()},
        "free_parameters": list(model.fit_keys),
        "train_nll": float(fit["likelihood"]),
        "test_nll": float(test_nll),
        "test_bits_per_trial": float(-test_nll / (len(test_data["choice"]) * np.log(2))),
        "truth_train_nll": truth_train_nll,
        "truth_test_nll": truth_test_nll,
        "n_train": int(len(train_data["choice"])),
        "n_test": int(len(test_data["choice"])),
        "fit_seconds": float(time.time() - started),
        "success": bool(fit["success"]),
        "n_iterations": int(fit["n_iterations"]),
        "max_iterations": MAX_ITERATIONS,
        "n_reps": N_REPS,
        "de_tol": DE_TOL,
        "fit_seed": FIT_SEED,
        "score_seed": SCORE_SEED,
        "generation_seed_train": dataset_meta["generation_seed_train"],
        "generation_seed_test": dataset_meta["generation_seed_test"],
        "dataset_file": dataset_meta["file"],
        "dataset_file_sha256": dataset_meta["file_sha256"],
        "dataset_content_sha256": dataset_meta["content_sha256"],
        "train_trial_ids_sha256": dataset_meta["train_trial_ids_sha256"],
        "test_trial_ids_sha256": dataset_meta["test_trial_ids_sha256"],
        "guess_model": GUESS_MODEL,
        "likelihood_params": RESPONDED_LIKELIHOOD_PARAMS,
        "censor_at": CENSOR_AT,
        "min_rt": MIN_RT[rig],
        "warm_start_fit": str(family_fit_path(root, job["candidate"], mouse)),
        "resumed_from_generation": fit["resumed_from_generation"],
    }
    tmp = out.with_suffix(".tmp")
    with tmp.open("wb") as stream:
        pickle.dump(result, stream)
    tmp.replace(out)
    if ckpt.exists():
        ckpt.unlink()
    model.simulator.clear_cache()
    logger.info("saved %s: test %.4f bits/trial", out, result["test_bits_per_trial"])
    return result


def parameter_bounds(family):
    spec = FAMILIES[family]
    free, _ = make_params(spec["variant"], GUESS_MODEL, front_end=spec["front_end"], ugm=spec["ugm"])
    return {key: (float(value.lower_bound), float(value.upper_bound)) for key, value in free.items()}


def audit(inputs, root):
    mouse_names = mice(inputs)
    if len(inputs["choice"]) != EXPECTED_TRIALS:
        raise ValueError("expected {} joint responded trials, found {}".format(EXPECTED_TRIALS, len(inputs["choice"])))
    if len(set(inputs["agg_code"].astype(str))) != EXPECTED_TRIALS:
        raise ValueError("joint trial IDs are not unique")
    rows = []
    counts = {mouse: int(np.sum(inputs["subject_id"].astype(str) == mouse)) for mouse in mouse_names}
    for family in FAMILY_ORDER:
        bounds = parameter_bounds(family)
        for mouse in mouse_names:
            fit = load_fit(root, family, mouse)
            if int(fit["n_train"]) != counts[mouse]:
                raise ValueError("{} {} n_train does not match inputs".format(family, mouse))
            contacts = []
            for key, (lo, hi) in bounds.items():
                value = float(fit["parameters"][key])
                if value <= lo + AT_BOUND * (hi - lo):
                    contacts.append(key + ":lo")
                elif value >= hi - AT_BOUND * (hi - lo):
                    contacts.append(key + ":hi")
            rows.append({
                "family": family,
                "mouse": mouse,
                "path": str(family_fit_path(root, family, mouse)),
                "n_train": int(fit["n_train"]),
                "success": bool(fit["success"]),
                "free_parameters": list(fit["free_parameters"]),
                "bound_contacts": contacts,
                "parameters": {key: float(value) for key, value in fit["parameters"].items()},
            })
    result = {
        "inputs": INPUTS,
        "n_trials": int(len(inputs["choice"])),
        "n_mice": len(mouse_names),
        "trial_ids_sha256": ids_digest(inputs["agg_code"].astype(str)),
        "per_mouse_counts": counts,
        "families": list(FAMILY_ORDER),
        "fit_seed": FIT_SEED,
        "score_seed": SCORE_SEED,
        "n_reps": N_REPS,
        "max_iterations": MAX_ITERATIONS,
        "fits": rows,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return result


def validate_fit_outputs(inputs, jobs, output_folder):
    records = []
    for job in jobs:
        path = fit_path(output_folder, job)
        if not path.exists():
            raise FileNotFoundError("missing recovery output: {}".format(path))
        with path.open("rb") as stream:
            result = pickle.load(stream)
        for key in ("mouse", "generator", "candidate", "replicate"):
            if result.get(key) != job[key]:
                raise ValueError("{}: {} mismatch".format(path, key))
        if not result.get("success") or not np.isfinite(result.get("test_nll", np.nan)):
            raise ValueError("{}: failed or non-finite fit".format(path))
        records.append(result)
    grouped = {}
    for result in records:
        key = (result["mouse"], result["generator"], result["replicate"])
        signature = tuple(result[name] for name in (
            "dataset_content_sha256", "train_trial_ids_sha256", "test_trial_ids_sha256",
            "n_train", "n_test", "generation_seed_train", "generation_seed_test",
        ))
        grouped.setdefault(key, set()).add(signature)
    if any(len(signatures) != 1 for signatures in grouped.values()):
        raise ValueError("candidate outputs disagree on their paired synthetic data")
    print("validated {} finite successful fits across {} synthetic pairs".format(len(records), len(grouped)))
    for key in sorted(grouped):
        candidates = sorted(r["candidate"] for r in records if (r["mouse"], r["generator"], r["replicate"]) == key)
        print("{} gen={} rep{}: {}".format(key[0], key[1], key[2], " ".join(candidates)))


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s", force=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", default=INPUTS)
    parser.add_argument("--datasets", default=DATASETS)
    parser.add_argument("--out-dir", default=OUTPUT)
    parser.add_argument("--audit", action="store_true")
    parser.add_argument("--audit-output", type=Path, help="with --audit, also save the JSON audit")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--generate-job", type=int)
    parser.add_argument("--generate-all", action="store_true", help="serial CPU generation for all 120 pairs")
    parser.add_argument("--finalize-datasets", action="store_true")
    # fit_mouse_ddm.slurm uses the repository's historical underscore spelling;
    # retain the hyphenated CLI spelling as an equivalent human-facing alias.
    parser.add_argument("--job-id", "--job_id", dest="job_id", type=int)
    parser.add_argument("--validate-jobs", type=int, nargs="+", help="validate selected fit job IDs")
    parser.add_argument("--validate-fits", action="store_true", help="require and validate all 720 fit outputs")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    root = processed_root()
    inputs = responded_only(load_inputs(root / args.inputs))
    datasets_folder, output_folder = root / args.datasets, root / args.out_dir
    pairs, jobs = dataset_grid(inputs), fit_grid(inputs)
    if args.audit:
        result = audit(inputs, root)
        if args.audit_output:
            args.audit_output.parent.mkdir(parents=True, exist_ok=True)
            args.audit_output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    elif args.list:
        print("{} dataset pairs; {} candidate fits".format(len(pairs), len(jobs)))
        print("families: {}".format(" ".join(FAMILY_ORDER)))
        for index, job in enumerate(jobs):
            if index < 12:
                print(index, job)
    elif args.generate_job is not None:
        generate_pair(inputs, pairs[args.generate_job], root, datasets_folder, args.force)
    elif args.generate_all:
        for index, pair in enumerate(pairs):
            logger.info("dataset pair %d/%d", index + 1, len(pairs))
            generate_pair(inputs, pair, root, datasets_folder, args.force)
        finalize_datasets(inputs, datasets_folder)
    elif args.finalize_datasets:
        finalize_datasets(inputs, datasets_folder)
    elif args.job_id is not None:
        run_fit(inputs, jobs[args.job_id], root, datasets_folder, output_folder, args.force)
    elif args.validate_jobs:
        validate_fit_outputs(inputs, [jobs[index] for index in args.validate_jobs], output_folder)
    elif args.validate_fits:
        validate_fit_outputs(inputs, jobs, output_folder)
    else:
        parser.error("choose --audit, --list, generation/finalization, fit/validation mode")


if __name__ == "__main__":
    main()
