"""Build, but never submit, lambda-by-urgency profile task rows.

Run only after the primary 720-fit aggregation has written the immutable
``profile_selection.json``.  The resulting CSV can be watched by the standard
autosubmit workflow with ``MODULE=scripts.ddm.figure5_model_recovery_profile``.
Python 3.6 compatible; ``--check`` reads only the tracked CSV.
"""

import argparse
import csv
import json
from pathlib import Path


DEFAULT_SELECTION = Path("dissemination/figure5_model_recovery_2026-12-22/v001/profile_selection.json")
DEFAULT_OUTPUT = Path("scripts/slurm/tasks_2026-12-22_figure5_recovery_profiles.csv")
PROFILE_FOLDER = "recovery_figure5_six_profiles_2026-12-22_v1"


def jobs(selection):
    result = []
    for selected in selection["selections"]:
        for i, leak in enumerate(selected["leak_grid"]):
            for j, urgency in enumerate(selected["urgency_grid"]):
                result.append((selected, i, j, float(leak), float(urgency)))
    assert len(result) == int(selection["n_jobs"])
    return result


def validate(rows):
    assert len(rows) > 0
    assert sorted(int(row["index"]) for row in rows) == list(range(len(rows)))
    assert len(set(row["out"] for row in rows)) == len(rows)
    assert set(row["batch"] for row in rows) == {"figure5_recovery_profile"}
    assert set(row["family"] for row in rows) == {"power_leak_urgency", "power_ugm"}
    assert all("--selection" in row["args"] for row in rows)
    return rows


def build(selection_path):
    selection = json.loads(selection_path.read_text())
    args = "--selection {} --out-dir ddm/{}".format(selection_path, PROFILE_FOLDER)
    rows = []
    for index, (selected, i, j, leak, urgency) in enumerate(jobs(selection)):
        name = "{}_{}_rep{}_li{}_ui{}.pkl".format(selected["family"], selected["mouse"], selected["replicate"], i, j)
        rows.append({
            "batch": "figure5_recovery_profile", "priority": 0, "index": index,
            "family": selected["family"], "mouse": selected["mouse"], "replicate": selected["replicate"],
            "leak_index": i, "urgency_index": j, "leak_rate": leak, "time_constant": urgency,
            "out": "ddm/{}/{}".format(PROFILE_FOLDER, name),
            "est_hours": 4.0, "time_hours": 8.0, "args": args,
        })
    return validate(rows)


def read(path):
    with path.open("r", newline="") as stream:
        return validate(list(csv.DictReader(stream)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selection", type=Path, default=DEFAULT_SELECTION)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = read(args.output) if args.check else build(args.selection)
    print("{} profile tasks across {} families".format(len(rows), len(set(row["family"] for row in rows))))
    if args.check:
        print("validated", args.output)
        return
    if args.output.exists():
        raise IOError("refusing to overwrite {}".format(args.output))
    with args.output.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader(); writer.writerows(rows)
    print(args.output)


if __name__ == "__main__":
    main()
