"""Build, but never submit, the six-family Figure 5 recovery task table.

The tracked table has 720 rows (120 fixed synthetic pairs x six candidates).
``--check`` is standard-library-only and does not unpickle NumPy fits, so it
works with the Python 3.6 interpreter on Hyak login nodes.
"""

import argparse
import csv
import math
import os
import pickle
from collections import Counter
from pathlib import Path


FAMILIES = [
    ("power_leak_urgency", "fits_joint_power_integrators", "L1U1V1Z0G1"),
    ("power_urgency", "fits_joint_power_integrators", "L0U1V1Z0G1"),
    ("power_leak", "fits_joint_power_integrators", "L1U0V1Z0G1"),
    ("leak_urgency", "fits_joint_unfreeze_integrators", "L1U1V1Z0G1"),
    ("power_ugm", "fits_joint_power_ugm", "L1U1V1Z0G1"),
    ("norm_leak", "fits_joint_norm_integrators", "L1U0V1Z0G1"),
]
N_REPLICATES = 2
DATASETS = "recovery_datasets_figure5_six_2026-12-22_v1"
OUTPUT_FOLDER = "recovery_figure5_six_2026-12-22_v1"
OUTPUT = Path("scripts/slurm/tasks_2026-12-22_figure5_recovery.csv")
LOCAL_PROCESSED = Path("/mnt/data/processed")
DEFAULT_PROCESSED = LOCAL_PROCESSED if LOCAL_PROCESSED.exists() else Path("/gscratch/walkerlab/vaibhav/mouse-pulse-data/processed")
PROCESSED = Path(os.environ.get("PROCESSED_DIR", str(DEFAULT_PROCESSED)))
DDM = PROCESSED / "ddm"


def limit(hours):
    return min(48.0, max(2.0, math.ceil((hours * 1.8 + 0.5) * 2.0) / 2.0))


def validate(rows):
    assert len(rows) == 720
    assert sorted(int(row["index"]) for row in rows) == list(range(720))
    assert len(set(row["out"] for row in rows)) == 720
    assert set(row["batch"] for row in rows) == {"figure5_recovery"}
    assert set(row["candidate"] for row in rows) == set(item[0] for item in FAMILIES)
    assert set(Counter(row["candidate"] for row in rows).values()) == {120}
    assert set(Counter(row["generator"] for row in rows).values()) == {120}
    assert set(Counter((row["generator"], row["candidate"]) for row in rows).values()) == {20}
    assert all("--datasets ddm/{}".format(DATASETS) in row["args"] for row in rows)
    assert all("--out-dir ddm/{}".format(OUTPUT_FOLDER) in row["args"] for row in rows)
    return rows


def read_tracked(path):
    if not path.exists():
        raise IOError("tracked task table is missing: {}".format(path))
    with path.open("r", newline="") as stream:
        return validate(list(csv.DictReader(stream)))


def build():
    times, mice = {}, set()
    for family, folder, variant in FAMILIES:
        paths = sorted((DDM / folder).glob("*_{}_all.pkl".format(variant)))
        assert len(paths) == 10, "{}: expected 10 full-data fits".format(family)
        for path in paths:
            with path.open("rb") as stream:
                fit = pickle.load(stream)
            assert fit["variant"] == variant and fit["split"] == "all"
            times[(family, fit["mouse"])] = float(fit["fit_seconds"]) / 3600.0
            mice.add(fit["mouse"])
    mice = sorted(mice)
    assert len(mice) == 10
    args = "--datasets ddm/{datasets} --out-dir ddm/{output}".format(datasets=DATASETS, output=OUTPUT_FOLDER)
    rows = []
    index = 0
    for replicate in range(N_REPLICATES):
        for generator, _, _ in FAMILIES:
            for mouse in mice:
                for candidate, _, _ in FAMILIES:
                    estimate = times[(candidate, mouse)]
                    rows.append({
                        "batch": "figure5_recovery",
                        "priority": 0 if (replicate == 0 and generator in ("power_leak_urgency", "power_ugm") and mouse == mice[0]) else 1,
                        "index": index,
                        "mouse": mouse,
                        "replicate": replicate,
                        "generator": generator,
                        "candidate": candidate,
                        "out": "ddm/{}/{}_gen-{}_fit-{}_rep{}.pkl".format(OUTPUT_FOLDER, mouse, generator, candidate, replicate),
                        "est_hours": round(estimate, 2),
                        "time_hours": limit(estimate),
                        "args": args,
                    })
                    index += 1
    return validate(rows)


def summarize(rows):
    print("{} tasks: 6 generators x 6 candidates x 10 mice x 2 replicates".format(len(rows)))
    for key, count in sorted(Counter((row["candidate"], float(row["time_hours"])) for row in rows).items()):
        print("{} {:g}h: {}".format(key[0], key[1], count))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        rows = read_tracked(args.output)
        summarize(rows)
        print("validated tracked table without loading NumPy fit pickles: {}".format(args.output))
        return
    rows = build()
    summarize(rows)
    if args.output.exists():
        raise IOError("refusing to overwrite {}".format(args.output))
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(args.output)


if __name__ == "__main__":
    main()
