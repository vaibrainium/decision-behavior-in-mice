"""Build, but never submit, matched no-pulse zero/free-leak fit tasks.

The two CV variants use the original Figure 3 control-only folds and 15
simulation repetitions.  The full-control fits use 50 repetitions, matching
the saved full-data ACC-ME fits used for Figure 3 parameter/prediction work.
All outputs go to a new directory and existing manuscript fits are untouched.
"""

from __future__ import annotations

import argparse
import math
import pickle
from pathlib import Path

import pandas as pd

from config import dir_config
from scripts.ddm.fit_mouse_ddm import build_grid, load_inputs, responded_only


DDM = Path(dir_config.data.processed) / "ddm"
INPUT = DDM / "ddm_inputs_global.npz"
OUTPUT = Path("scripts/slurm/tasks_2026-12-21_no_pulse_leak.csv")
FIT_FOLDER = "fits_no_pulse_leak_2026-12-21_v1"
VARIANTS = ["L0U0V1Z0G1", "L1U0V1Z0G1"]
CV_SPLITS = [f"ccv{k}" for k in range(5)]
FULL_SPLITS = ["control"]


def limit(hours: float) -> float:
    return min(16.0, max(1.0, math.ceil((hours * 1.5 + 0.25) * 2) / 2))


def existing_times() -> tuple[dict[tuple[str, str, str], float], dict[str, float]]:
    cv = {}
    ratios: dict[str, list[float]] = {}
    for variant in VARIANTS:
        folder = DDM / "fits_resp_fast_only"
        for path in folder.glob(f"*_{variant}_ccv*.pkl"):
            with path.open("rb") as stream:
                fit = pickle.load(stream)
            key = (fit["mouse"], fit["variant"], fit["split"])
            cv[key] = float(fit["fit_seconds"]) / 3600
    assert len(cv) == 100
    for mouse in sorted({key[0] for key in cv}):
        ratios[mouse] = [
            cv[(mouse, VARIANTS[1], split)] / cv[(mouse, VARIANTS[0], split)]
            for split in CV_SPLITS
        ]
    median_ratio = {mouse: float(pd.Series(values).median()) for mouse, values in ratios.items()}
    return cv, median_ratio


def full_zero_times() -> dict[str, float]:
    result = {}
    for path in (DDM / "fits_resp_final").glob(f"*_{VARIANTS[0]}_control.pkl"):
        with path.open("rb") as stream:
            fit = pickle.load(stream)
        assert fit["n_reps"] == 50 and fit["guess_model"] == "fast_only"
        result[fit["mouse"]] = float(fit["fit_seconds"]) / 3600
    assert len(result) == 10
    return result


def build() -> pd.DataFrame:
    inputs = responded_only(load_inputs(INPUT))
    cv_times, leak_ratio = existing_times()
    zero_full = full_zero_times()
    rows = []

    cv_args = (
        "--responded_only --guess_model fast_only --inputs ddm/ddm_inputs_global.npz "
        "--n_reps 15 --variants L0U0V1Z0G1 L1U0V1Z0G1 "
        f"--splits {' '.join(CV_SPLITS)} --warm_start_from ddm/fits_resp_fast_only "
        f"--out_dir ddm/{FIT_FOLDER}"
    )
    for index, job in enumerate(build_grid(inputs, VARIANTS, CV_SPLITS)):
        hours = cv_times[(job["mouse"], job["variant"], job["split"])]
        rows.append(
            {
                "batch": "NP_leak_cv",
                "priority": 1,
                "index": index,
                **job,
                "out": f"ddm/{FIT_FOLDER}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                "est_hours": round(hours, 2),
                "time_hours": limit(hours),
                "args": cv_args,
            }
        )

    full_args = (
        "--responded_only --guess_model fast_only --inputs ddm/ddm_inputs_global.npz "
        "--n_reps 50 --variants L0U0V1Z0G1 L1U0V1Z0G1 --splits control "
        "--warm_start_from ddm/fits_resp_final "
        f"--out_dir ddm/{FIT_FOLDER}"
    )
    for index, job in enumerate(build_grid(inputs, VARIANTS, FULL_SPLITS)):
        base = zero_full[job["mouse"]]
        hours = base if job["variant"] == VARIANTS[0] else base * max(1.5, leak_ratio[job["mouse"]])
        rows.append(
            {
                "batch": "NP_leak_full",
                "priority": 0,
                "index": index,
                **job,
                "out": f"ddm/{FIT_FOLDER}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                "est_hours": round(hours, 2),
                "time_hours": limit(hours),
                "args": full_args,
            }
        )

    frame = pd.DataFrame(rows)
    assert len(frame) == 120
    assert frame.groupby("batch").size().to_dict() == {"NP_leak_cv": 100, "NP_leak_full": 20}
    assert not frame.duplicated(["batch", "index"]).any()
    assert frame.out.is_unique
    assert not frame.out.map(lambda value: (Path(dir_config.data.processed) / value).exists()).any()
    return frame


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--check", action="store_true", help="validate and summarize without writing")
    args = parser.parse_args()
    frame = build()
    print(frame.groupby(["batch", "time_hours"]).size().to_string())
    if not args.check:
        if args.output.exists():
            raise FileExistsError(f"refusing to overwrite {args.output}")
        frame.to_csv(args.output, index=False)
        print(args.output)


if __name__ == "__main__":
    main()
