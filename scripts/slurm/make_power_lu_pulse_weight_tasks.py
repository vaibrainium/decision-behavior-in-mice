"""Build, but never submit, matched pulse-weight extension fit tasks.

The tracked CSV is intentionally checkable with the Python 3.6 interpreter on
Hyak login nodes.  Generating a fresh table reads the archived Figure-5 fit
times and therefore must run in the repository container; ``--check`` only
validates the committed CSV with the standard library.
"""

import argparse
import csv
import math
import os
import pickle
from collections import Counter
from pathlib import Path


LOCAL_PROCESSED = Path("/mnt/data/processed")
DEFAULT_PROCESSED = LOCAL_PROCESSED if LOCAL_PROCESSED.exists() else Path(
    "/gscratch/walkerlab/vaibhav/mouse-pulse-data/processed"
)
PROCESSED = Path(os.environ.get("PROCESSED_DIR", str(DEFAULT_PROCESSED)))
DDM = PROCESSED / "ddm"
REFERENCE = DDM / "fits_joint_power_integrators"
VARIANT = "L1U1V1Z0G1"
SPLITS = ["cv0", "cv1", "cv2", "cv3", "cv4", "all"]
OUTPUT = Path("scripts/slurm/tasks_2026-12-22_power_lu_pulse_weight.csv")

FAMILIES = {
    "PW_power_ref": {
        "folder": "fits_power_lu_pulse_weight_ref_2026-12-22_v1",
        "flag": "",
        "time_multiplier": 1.0,
    },
    "PW_power_shared": {
        "folder": "fits_power_lu_pulse_weight_shared_2026-12-22_v1",
        "flag": "--pulse_weight",
        "time_multiplier": 1.25,
    },
    "PW_power_timing": {
        "folder": "fits_power_lu_pulse_weight_timing_2026-12-22_v1",
        "flag": "--pulse_time_weights",
        "time_multiplier": 1.5,
    },
}


def limit(hours):
    buckets = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48]
    wanted = max(1.0, hours * 1.75 + 0.25)
    return next((value for value in buckets if value >= wanted), 48)


def archived_fits():
    fits = {}
    mice = set()
    total = 0
    for path in REFERENCE.glob("*_{}_*.pkl".format(VARIANT)):
        with path.open("rb") as stream:
            fit = pickle.load(stream)
        if fit["split"] not in SPLITS:
            continue
        assert fit["variant"] == VARIANT
        assert fit["n_reps"] == 15 and fit["guess_model"] == "fast_only"
        assert fit.get("front_end") == "power"
        assert fit["likelihood_params"] == {
            "method": "qmle_censored", "nbins": 9,
            "rt_nllh_weight": 1.0, "include_censored": False,
        }
        key = (fit["mouse"], fit["split"])
        fits[key] = float(fit["fit_seconds"]) / 3600.0
        mice.add(fit["mouse"])
        if fit["split"] == "all":
            total += int(fit["n_train"])
    assert len(mice) == 10 and len(fits) == 60
    assert total == 25493
    return sorted(mice), fits


def validate(rows):
    assert len(rows) == 180
    assert len(set(row["out"] for row in rows)) == 180
    assert len(set((row["batch"], int(row["index"])) for row in rows)) == 180
    assert set(row["batch"] for row in rows) == set(FAMILIES)
    assert set(Counter(row["batch"] for row in rows).values()) == {60}
    assert set(Counter((row["batch"], row["split"]) for row in rows).values()) == {10}
    for batch, settings in FAMILIES.items():
        family = [row for row in rows if row["batch"] == batch]
        assert sorted(int(row["index"]) for row in family) == list(range(60))
        assert all(settings["folder"] in row["out"] for row in family)
        assert all(settings["folder"] in row["args"] for row in family)
        assert all("--responded_only" in row["args"] for row in family)
        assert all("--guess_model fast_only" in row["args"] for row in family)
        assert all("--front_end power" in row["args"] for row in family)
        assert all("--n_reps 15" in row["args"] for row in family)
        assert all("--inputs ddm/ddm_inputs_global_ucla_nofreeze.npz" in row["args"] for row in family)
        assert all(settings["flag"] in row["args"] for row in family)
    assert all("--pulse_weight" not in row["args"] for row in rows if row["batch"] == "PW_power_ref")
    assert all("--pulse_time_weights" not in row["args"] for row in rows if row["batch"] != "PW_power_timing")
    return rows


def read_tracked(path):
    if not path.exists():
        raise IOError("tracked task table is missing: {}".format(path))
    with path.open("r", newline="") as stream:
        return validate(list(csv.DictReader(stream)))


def build():
    mice, times = archived_fits()
    rows = []
    for batch, settings in FAMILIES.items():
        args = (
            "--responded_only --guess_model fast_only "
            "--inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --n_reps 15 "
            "--front_end power --variants {variant} --splits {splits} "
            "--warm_start_from ddm/fits_joint_power_integrators "
            "--out_dir ddm/{folder} {flag}"
        ).format(
            variant=VARIANT, splits=" ".join(SPLITS),
            folder=settings["folder"], flag=settings["flag"],
        ).strip()
        jobs = [
            (mouse, split) for split in SPLITS for mouse in mice
        ]
        for index, (mouse, split) in enumerate(jobs):
            estimate = times[(mouse, split)] * settings["time_multiplier"]
            rows.append({
                "batch": batch,
                "priority": 0 if split == "all" else 1,
                "index": index,
                "mouse": mouse,
                "variant": VARIANT,
                "split": split,
                "out": "ddm/{}/{}_{}_{}.pkl".format(
                    settings["folder"], mouse, VARIANT, split,
                ),
                "est_hours": round(estimate, 2),
                "time_hours": limit(estimate),
                "args": args,
            })
    return validate(rows)


def summary(rows):
    counts = Counter(
        (row["batch"], float(row["time_hours"])) for row in rows
    )
    for key in sorted(counts):
        print("{} {:g}h: {}".format(key[0], key[1], counts[key]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        rows = read_tracked(args.output)
        summary(rows)
        print("validated tracked table without loading NumPy fit pickles: {}".format(args.output))
        return
    rows = build()
    summary(rows)
    if args.output.exists():
        raise IOError("refusing to overwrite {}".format(args.output))
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(args.output)


if __name__ == "__main__":
    main()
