"""Build, but never submit, matched Figure-5 Z0/Z1 fit tasks.

This file intentionally remains compatible with the Python 3.6 interpreter on
the Hyak login nodes.  Both variants use the original responded-only joint
population, power-law front end, fast-only guesses, five Figure-5 folds, and
15-repetition fitting/scoring procedure.  Outputs are isolated from manuscript
fits in ``fits_fast_error_sz_2026-12-22_v1``.
"""

import argparse
import csv
import math
import os
import pickle
from collections import Counter
from pathlib import Path

LOCAL_PROCESSED = Path("/mnt/data/processed")
DEFAULT_PROCESSED = LOCAL_PROCESSED if LOCAL_PROCESSED.exists() else Path("/gscratch/walkerlab/vaibhav/mouse-pulse-data/processed")
PROCESSED = Path(os.environ.get("PROCESSED_DIR", str(DEFAULT_PROCESSED)))
DDM = PROCESSED / "ddm"
INPUT = DDM / "ddm_inputs_global_ucla_nofreeze.npz"
OUTPUT = Path("scripts/slurm/tasks_2026-12-22_fast_error_sz.csv")
FIT_FOLDER = "fits_fast_error_sz_2026-12-22_v1"
REFERENCE_FOLDER = DDM / "fits_joint_power_integrators"
VARIANTS = ["L1U1V1Z0G1", "L1U1V1Z1G1"]
SPLITS = ["cv0", "cv1", "cv2", "cv3", "cv4", "all"]


def limit(hours):
    return min(24.0, max(1.0, math.ceil((hours * 1.75 + 0.25) * 2) / 2))


def reference_times():
    times = {}
    for path in REFERENCE_FOLDER.glob("*_L1U1V1Z0G1_*.pkl"):
        with path.open("rb") as stream:
            fit = pickle.load(stream)
        if fit["split"] not in SPLITS:
            continue
        assert fit["variant"] == VARIANTS[0]
        assert fit["n_reps"] == 15 and fit["guess_model"] == "fast_only"
        assert fit.get("front_end") == "power"
        assert fit["likelihood_params"] == {
            "method": "qmle_censored",
            "nbins": 9,
            "rt_nllh_weight": 1.0,
            "include_censored": False,
        }
        times[(fit["mouse"], fit["split"])] = float(fit["fit_seconds"]) / 3600
    assert len(times) == 60, "expected 10 mice x 6 original Figure-5 fits"
    return times


def validate_rows(rows):
    """Validate a generated or tracked task table without importing fit pickles."""
    assert len(rows) == 120
    assert len(set(row["out"] for row in rows)) == 120
    assert len(set((row["batch"], str(row["index"])) for row in rows)) == 120
    assert set(Counter((row["variant"], row["split"]) for row in rows).values()) == {10}
    assert set(row["batch"] for row in rows) == {"fast_error_sz"}
    assert set(row["variant"] for row in rows) == set(VARIANTS)
    assert set(row["split"] for row in rows) == set(SPLITS)
    assert sorted(int(row["index"]) for row in rows) == list(range(120))
    assert all("--responded_only" in row["args"] for row in rows)
    assert all("--front_end power" in row["args"] for row in rows)
    assert all("--n_reps 15" in row["args"] for row in rows)
    assert all(FIT_FOLDER in row["out"] and FIT_FOLDER in row["args"] for row in rows)
    return rows


def read_tracked(path):
    if not path.exists():
        raise IOError("tracked task table is missing: {}".format(path))
    with path.open("r", newline="") as stream:
        return validate_rows(list(csv.DictReader(stream)))


def build():
    times = reference_times()
    mice = sorted(set(key[0] for key in times))
    assert len(mice) == 10
    full_n = 0
    for mouse in mice:
        path = REFERENCE_FOLDER / "{}_{}_all.pkl".format(mouse, VARIANTS[0])
        with path.open("rb") as stream:
            full_n += int(pickle.load(stream)["n_train"])
    assert full_n == 25493, "expected the exact 25,493 joint trials across mice"
    args = (
        "--responded_only --guess_model fast_only "
        "--inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --n_reps 15 "
        "--front_end power --variants {variants} --splits {splits} "
        "--warm_start_from ddm/fits_joint_power_integrators "
        "--out_dir ddm/{folder}"
    ).format(variants=" ".join(VARIANTS), splits=" ".join(SPLITS), folder=FIT_FOLDER)
    rows = []
    jobs = [
        {"mouse": mouse, "variant": variant, "split": split}
        for split in SPLITS for variant in VARIANTS for mouse in mice
    ]
    for index, job in enumerate(jobs):
        base = times[(job["mouse"], job["split"])]
        estimate = base if job["variant"] == VARIANTS[0] else 1.5 * base
        rows.append({
            "batch": "fast_error_sz",
            "priority": 0 if job["split"] == "all" else 1,
            "index": index,
            "mouse": job["mouse"],
            "variant": job["variant"],
            "split": job["split"],
            "out": "ddm/{folder}/{mouse}_{variant}_{split}.pkl".format(folder=FIT_FOLDER, **job),
            "est_hours": round(estimate, 2),
            "time_hours": limit(estimate),
            "args": args,
        })
    return validate_rows(rows)


def print_summary(rows):
    for key, count in sorted(Counter(
        (row["split"], row["variant"], float(row["time_hours"])) for row in rows
    ).items()):
        print("{} {} {:g}h: {}".format(key[0], key[1], key[2], count))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true", help="validate and summarize without writing")
    args = parser.parse_args()
    if args.check:
        rows = read_tracked(args.output)
        print_summary(rows)
        print("validated tracked task table without unpickling fit files: {}".format(args.output))
        return
    rows = build()
    print_summary(rows)
    if args.output.exists():
        raise IOError("refusing to overwrite {}".format(args.output))
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(args.output)


if __name__ == "__main__":
    main()
