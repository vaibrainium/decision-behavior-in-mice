"""Mouse-level uncertainty for model-data discrepancies in the selected Figure 6.

The selected Figure 6 uses saved full-fit ``power_leak_urgency`` predictions and
collapses pulse timing within mouse with observed schedule counts.  This script
reproduces that collapse, then estimates:

1. observed-minus-predicted directional pulse-choice contrast, where the
   contrast is P(right | right pulse) - P(right | left pulse) at matched
   baseline coherences; and
2. observed-minus-predicted mean RT across displayed pulse cells.

Mouse is the sampling unit.  No decision model is refit or resimulated.

Usage:
  .venv/bin/python -m scripts.paper.figure6_model_data_uncertainty --output NEW_DIRECTORY
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


SOURCE = Path("dissemination/figures/qc/fit_browser_2026-11-12_v7.json")
MODEL = "power_leak_urgency"
BOOTSTRAP_SEED = 20261213


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_and_collapse() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    browser = json.loads(SOURCE.read_text())
    assert MODEL in browser["families"]
    parts: list[pd.DataFrame] = []
    for family, tables in (("data", browser["data"]), (MODEL, browser["families"][MODEL])):
        for mouse in browser["mice"]:
            rows = pd.DataFrame(tables[mouse]["rows"], columns=browser["columns"])
            rows["mouse"] = mouse
            rows["family"] = family
            parts.append(rows)
    cells = pd.concat(parts, ignore_index=True)
    keys = ["mouse", "cond", "coh"]
    observed = cells.loc[cells.family.eq("data"), keys + ["n"]].rename(columns={"n": "schedule_n"})
    predicted = cells.loc[cells.family.eq(MODEL), keys]
    support = observed[keys].merge(predicted, on=keys, how="outer", indicator=True)
    assert support._merge.eq("both").all()
    cells = cells.merge(observed, on=keys, how="left", validate="many_to_one")
    assert cells.schedule_n.notna().all() and cells.schedule_n.gt(0).all()

    records: list[dict] = []
    control_records: list[dict] = []
    for family in ("data", MODEL):
        control = cells.loc[cells.family.eq(family) & cells.cond.eq("control")]
        for row in control.itertuples():
            control_records.append(
                {
                    "family": family,
                    "mouse": row.mouse,
                    "coh": row.coh,
                    "p": row.p,
                    "rt": row.rt,
                    "schedule_n": row.schedule_n,
                }
            )
        pulse = cells.loc[cells.family.eq(family) & cells.cond.ne("control")].copy()
        pulse["direction"] = pulse.cond.str.rsplit(n=1).str[-1]
        assert set(pulse.direction) == {"left", "right"}
        for (mouse, direction, coherence), rows in pulse.groupby(
            ["mouse", "direction", "coh"], sort=False
        ):
            weights = rows.schedule_n.to_numpy(float)
            records.append(
                {
                    "family": family,
                    "mouse": mouse,
                    "direction": direction,
                    "coh": coherence,
                    "p": np.average(rows.p, weights=weights),
                    "rt": np.average(rows.rt, weights=weights),
                    "schedule_n": weights.sum(),
                    "n_timing_cells": len(rows),
                }
            )
    pulse_cells = pd.DataFrame(records).sort_values(["family", "mouse", "direction", "coh"])
    counts = pulse_cells.groupby(["family", "mouse", "direction"]).coh.size().unstack("family")
    assert counts.notna().all().all() and counts.nunique(axis=1).eq(1).all()
    control_cells = pd.DataFrame(control_records).sort_values(["family", "mouse", "coh"])
    control_counts = control_cells.groupby(["family", "mouse"]).coh.size().unstack("family")
    assert control_counts.notna().all().all() and control_counts.nunique(axis=1).eq(1).all()
    return pulse_cells, control_cells, browser


def choice_contrast(pulse_cells: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    rows: list[dict] = []
    for family in ("data", MODEL):
        cells = pulse_cells.loc[pulse_cells.family.eq(family)]
        values = cells.pivot(index=["mouse", "coh"], columns="direction", values="p").dropna()
        weights = cells.pivot(index=["mouse", "coh"], columns="direction", values="schedule_n").loc[values.index]
        contrast = values.right - values.left
        paired_weight = (weights.right + weights.left) / 2
        for (mouse, coherence), value in contrast.items():
            rows.append(
                {
                    "family": family,
                    "mouse": mouse,
                    "coh": coherence,
                    "right_minus_left": value,
                    "paired_schedule_weight": paired_weight.loc[(mouse, coherence)],
                }
            )
    resolved = pd.DataFrame(rows)
    wide = resolved.pivot(index=["mouse", "coh"], columns="family", values="right_minus_left")
    assert wide.notna().all().all()
    wide["observed_minus_predicted"] = wide.data - wide[MODEL]
    wide = wide.reset_index()

    weight_table = resolved.loc[resolved.family.eq("data"), ["mouse", "coh", "paired_schedule_weight"]]
    wide = wide.merge(weight_table, on=["mouse", "coh"], validate="one_to_one")
    mouse_rows = []
    for mouse, values in wide.groupby("mouse"):
        zero = values.loc[values.coh.eq(0)]
        assert len(zero) == 1
        zero = zero.iloc[0]
        mouse_rows.append(
            {
                "mouse": mouse,
                "choice_contrast_observed": values.data.mean(),
                "choice_contrast_predicted": values[MODEL].mean(),
                "choice_discrepancy": values.observed_minus_predicted.mean(),
                "choice_contrast_zero_observed": zero.data,
                "choice_contrast_zero_predicted": zero[MODEL],
                "choice_discrepancy_zero": zero.observed_minus_predicted,
                "choice_discrepancy_schedule_weighted": np.average(
                    values.observed_minus_predicted, weights=values.paired_schedule_weight
                ),
                "n_matched_coherences": len(values),
            }
        )
    return wide, pd.DataFrame(mouse_rows)


def rt_discrepancy(pulse_cells: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    keys = ["mouse", "direction", "coh"]
    values = pulse_cells.pivot(index=keys, columns="family", values="rt")
    assert values.notna().all().all()
    values["observed_minus_predicted_s"] = values.data - values[MODEL]
    values = values.reset_index()
    weights = pulse_cells.loc[pulse_cells.family.eq("data"), keys + ["schedule_n"]]
    values = values.merge(weights, on=keys, validate="one_to_one")

    mouse_rows = []
    for mouse, mouse_values in values.groupby("mouse"):
        row = {
            "mouse": mouse,
            "rt_observed_s": mouse_values.data.mean(),
            "rt_predicted_s": mouse_values[MODEL].mean(),
            "rt_discrepancy_s": mouse_values.observed_minus_predicted_s.mean(),
            "rt_discrepancy_schedule_weighted_s": np.average(
                mouse_values.observed_minus_predicted_s, weights=mouse_values.schedule_n
            ),
            "n_rt_cells": len(mouse_values),
        }
        for direction in ("left", "right"):
            directional = mouse_values.loc[mouse_values.direction.eq(direction)]
            row[f"rt_discrepancy_{direction}_s"] = directional.observed_minus_predicted_s.mean()
        mouse_rows.append(row)
    return values, pd.DataFrame(mouse_rows)


def control_rt_discrepancy(control_cells: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    keys = ["mouse", "coh"]
    values = control_cells.pivot(index=keys, columns="family", values="rt")
    assert values.notna().all().all()
    values["observed_minus_predicted_s"] = values.data - values[MODEL]
    values = values.reset_index()
    weights = control_cells.loc[control_cells.family.eq("data"), keys + ["schedule_n"]]
    values = values.merge(weights, on=keys, validate="one_to_one")
    mouse_rows = []
    for mouse, mouse_values in values.groupby("mouse"):
        mouse_rows.append(
            {
                "mouse": mouse,
                "control_rt_discrepancy_s": mouse_values.observed_minus_predicted_s.mean(),
                "control_rt_discrepancy_schedule_weighted_s": np.average(
                    mouse_values.observed_minus_predicted_s, weights=mouse_values.schedule_n
                ),
                "n_control_rt_cells": len(mouse_values),
            }
        )
    return values, pd.DataFrame(mouse_rows)


def interval_row(values: pd.Series, estimand: str, unit: str, n_boot: int) -> tuple[dict, np.ndarray]:
    array = values.to_numpy(float)
    assert len(array) == 10 and np.isfinite(array).all()
    result = stats.bootstrap(
        (array,),
        np.mean,
        n_resamples=n_boot,
        confidence_level=.95,
        method="BCa",
        rng=np.random.default_rng(BOOTSTRAP_SEED),
    )
    distribution = np.asarray(result.bootstrap_distribution)
    percentile = np.quantile(distribution, [.025, .975])
    mean = float(array.mean())
    sd = float(array.std(ddof=1))
    sem = sd / np.sqrt(len(array))
    critical = stats.t.ppf(.975, len(array) - 1)
    q1, q3 = np.quantile(array, [.25, .75])
    iqr = q3 - q1
    shapiro = stats.shapiro(array)
    wilcoxon = stats.wilcoxon(array, alternative="two-sided", method="exact")
    return (
        {
            "estimand": estimand,
            "unit": unit,
            "n_mice": len(array),
            "mean": mean,
            "sd": sd,
            "median": float(np.median(array)),
            "mice_positive": int((array > 0).sum()),
            "bca95_low": float(result.confidence_interval.low),
            "bca95_high": float(result.confidence_interval.high),
            "percentile95_low": float(percentile[0]),
            "percentile95_high": float(percentile[1]),
            "paired_t95_low": mean - critical * sem,
            "paired_t95_high": mean + critical * sem,
            "cohen_dz": mean / sd,
            "wilcoxon_w": float(wilcoxon.statistic),
            "wilcoxon_two_sided_p": float(wilcoxon.pvalue),
            "shapiro_w": float(shapiro.statistic),
            "shapiro_p": float(shapiro.pvalue),
            "iqr_outliers": int(((array < q1 - 1.5 * iqr) | (array > q3 + 1.5 * iqr)).sum()),
            "n_boot": n_boot,
            "bootstrap_seed": BOOTSTRAP_SEED,
        },
        distribution,
    )


def summarize(output: Path, pulse_cells: pd.DataFrame, control_cells: pd.DataFrame, n_boot: int) -> None:
    choice_resolved, choice_mouse = choice_contrast(pulse_cells)
    rt_resolved, rt_mouse = rt_discrepancy(pulse_cells)
    control_rt_resolved, control_rt_mouse = control_rt_discrepancy(control_cells)
    per_mouse = (
        choice_mouse.merge(rt_mouse, on="mouse", validate="one_to_one")
        .merge(control_rt_mouse, on="mouse", validate="one_to_one")
    )
    assert len(per_mouse) == 10

    choice_resolved.to_csv(output / "choice_contrast_by_mouse_coherence.csv", index=False)
    rt_resolved.to_csv(output / "rt_discrepancy_by_mouse_cell.csv", index=False)
    control_rt_resolved.to_csv(output / "control_rt_discrepancy_by_mouse_cell.csv", index=False)
    per_mouse.to_csv(output / "per_mouse_discrepancies.csv", index=False)

    targets = (
        ("choice_direction_contrast_equal_coherence", per_mouse.choice_discrepancy * 100, "percentage points"),
        (
            "choice_direction_contrast_zero_coherence",
            per_mouse.choice_discrepancy_zero * 100,
            "percentage points",
        ),
        (
            "choice_direction_contrast_schedule_weighted_sensitivity",
            per_mouse.choice_discrepancy_schedule_weighted * 100,
            "percentage points",
        ),
        ("pulse_rt_equal_cell", per_mouse.rt_discrepancy_s * 1000, "ms"),
        (
            "pulse_rt_schedule_weighted_sensitivity",
            per_mouse.rt_discrepancy_schedule_weighted_s * 1000,
            "ms",
        ),
        ("pulse_rt_left_equal_cell", per_mouse.rt_discrepancy_left_s * 1000, "ms"),
        ("pulse_rt_right_equal_cell", per_mouse.rt_discrepancy_right_s * 1000, "ms"),
        ("control_rt_equal_cell_secondary", per_mouse.control_rt_discrepancy_s * 1000, "ms"),
        (
            "control_rt_schedule_weighted_secondary",
            per_mouse.control_rt_discrepancy_schedule_weighted_s * 1000,
            "ms",
        ),
    )
    rows, distributions = [], []
    for name, values, unit in targets:
        row, distribution = interval_row(values, name, unit, n_boot)
        rows.append(row)
        distributions.append(pd.DataFrame({"estimand": name, "bootstrap_mean": distribution}))
    pd.DataFrame(rows).to_csv(output / "uncertainty_summary.csv", index=False)
    pd.concat(distributions, ignore_index=True).to_csv(output / "bootstrap_distributions.csv.gz", index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--n-boot", default=100_000, type=int)
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite {args.output}")
    args.output.mkdir(parents=True)

    pulse_cells, control_cells, browser = load_and_collapse()
    pulse_cells.to_csv(args.output / "timing_collapsed_pulse_cells.csv", index=False)
    control_cells.to_csv(args.output / "control_cells.csv", index=False)
    summarize(args.output, pulse_cells, control_cells, args.n_boot)
    summary = pd.read_csv(args.output / "uncertainty_summary.csv")
    manifest = {
        "source": str(SOURCE),
        "source_sha256": sha256(SOURCE),
        "model": MODEL,
        "browser_made": browser.get("made"),
        "n_mice": int(pulse_cells.mouse.nunique()),
        "n_observed_pulse_cells": int(pulse_cells.family.eq("data").sum()),
        "n_predicted_pulse_cells": int(pulse_cells.family.eq(MODEL).sum()),
        "n_observed_control_cells": int(control_cells.family.eq("data").sum()),
        "n_predicted_control_cells": int(control_cells.family.eq(MODEL).sum()),
        "timing_collapse": "observed schedule-count weighting within mouse, direction, and coherence",
        "primary_choice_estimand": "equal mean across matched coherences of observed minus predicted [P(right|right pulse)-P(right|left pulse)]",
        "primary_rt_estimand": "equal mean across displayed pulse direction x coherence cells of observed minus predicted mean RT",
        "sampling_unit": "mouse; timing/coherence cells, trials, and simulations are repeated measures",
        "interval": "95% BCa bootstrap across 10 mouse-level discrepancies",
        "n_boot": args.n_boot,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "new_model_fits": False,
        "new_simulations": False,
        "saved_prediction_precision": "four decimal places",
        "base_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip(),
        "script_sha256": sha256(Path(__file__)),
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
