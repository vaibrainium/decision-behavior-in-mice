"""Evaluate the pre-specified transient-channel criteria A and A2.

Rules 1--3 and 5 match ``score_pw_criteria``. Rule 4 requires fe_h > 0.05
in the full pulse fit and at least three of five pcv folds for both PSUIM6
and PSUIM7 (A2: positive-side fold median). Outputs per-mouse and summary CSVs.

Usage:
  .venv/bin/python -m scripts.paper.score_transient_criteria <score directory>
"""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from scripts.paper.score_pw_criteria import eg2
from scripts.paper.score_transient_fits import NEW, PAIRS

DDM = Path("/mnt/data/processed/ddm")
SPECIAL = ["PSUIM6", "PSUIM7"]
THRESH = 0.05


def main(directory):
    held = pd.read_csv(directory / "heldout/cells.csv.gz")
    rep = pd.read_csv(directory / "heldout/reproduction.csv")
    rep["diff"] = rep.recomputed - rep.stored
    print("reproduction (recomputed - stored test NLL, per fold):\n",
          rep.groupby("family")["diff"].agg(
              mean="mean", max_abs=lambda x: x.abs().max()).round(3).to_string())

    score_cols = ["choice_nll", "rt_nll", "penalty"]
    totals = (held.groupby(["family", "mouse", "seed"])[score_cols]
              .sum().sum(axis=1).rename("nll").reset_index())
    parts = (held.groupby(["family", "mouse", "seed"])[["choice_nll", "rt_nll"]]
             .sum().reset_index())

    key = ["condition", "mouse", "fold", "family", "seed"]
    side1 = held[held.side == 1][key + ["n", "p_side", "coherence", "scheduled_pulse"]].rename(
        columns={"n": "k", "p_side": "p1"})
    side0 = held[held.side == 0][key + ["n"]].rename(columns={"n": "n0"})
    cells = side1.merge(side0, on=key)
    cells["n"] = cells.k + cells.n0
    early = cells[(cells.scheduled_pulse.abs() == 1) &
                  cells.coherence.abs().isin([0, 9, 18])].copy()
    early["r"] = ((early.k - early.p1 * early.n) *
                  np.sign(early.scheduled_pulse))
    resid = (early.groupby(["family", "mouse", "seed"])[["r", "n"]].sum()
             .pipe(lambda x: x.r / x.n)
             .groupby(["family", "mouse"]).mean().rename("resid"))

    control = pd.read_csv(directory / "control/cells.csv.gz")
    control = control[control.scored == "control"].copy()
    control["excess"] = 2 * (control.choice_nll - control.sat) - [
        eg2(int(n), p) for n, p in zip(control.n, control.p1)]
    ctrl = control.groupby(["family", "seed"]).excess.sum()
    ctrl_mouse = (control.groupby(["family", "mouse", "seed"]).excess.sum()
                  .groupby(["family", "mouse"]).mean())

    rows, summaries = [], []
    for family, baseline in PAIRS.items():
        x = totals[totals.family == family].merge(
            totals[totals.family == baseline], on=["mouse", "seed"], suffixes=("", "_base"))
        x["d"] = x.nll - x.nll_base
        mouse = x.groupby("mouse").d.agg(mean="mean", sd="std").reset_index()
        pc = parts[parts.family == family].merge(
            parts[parts.family == baseline], on=["mouse", "seed"], suffixes=("", "_base"))
        pc = (pc.assign(d_choice=pc.choice_nll - pc.choice_nll_base,
                        d_rt=pc.rt_nll - pc.rt_nll_base)
              .groupby("mouse")[["d_choice", "d_rt"]].mean())
        mouse = mouse.merge(pc, on="mouse")
        mouse["improved"] = (mouse["mean"] < -2 * mouse["sd"]) & (mouse["mean"] < -2)
        mouse["improved_loose"] = (mouse["mean"] < 0) & (mouse["mean"].abs() > mouse["sd"])

        folder, variant = NEW[family]
        for i, row in mouse.iterrows():
            full = pickle.load(open(DDM / folder / f"{row.mouse}_{variant}_pulse.pkl", "rb"))["parameters"]
            folds = [pickle.load(open(DDM / folder / f"{row.mouse}_{variant}_pcv{k}.pkl", "rb"))
                     ["parameters"]["fe_h"] for k in range(5)]
            mouse.loc[i, "fe_h_full"] = full["fe_h"]
            mouse.loc[i, "fe_tau_h_full"] = full["fe_tau_h"]
            mouse.loc[i, "fe_h_pcv_median"] = np.median(folds)
            mouse.loc[i, "folds_h_gt"] = sum(v > THRESH for v in folds)
            mouse.loc[i, "mech"] = full["fe_h"] > THRESH and sum(v > THRESH for v in folds) >= 3
            mouse.loc[i, "mech_loose"] = np.median(folds) > THRESH
            mouse.loc[i, "resid_new_pp"] = 100 * resid[family, row.mouse]
            mouse.loc[i, "resid_const_pp"] = 100 * resid[baseline, row.mouse]
            mouse.loc[i, "ctrl_excess_new"] = ctrl_mouse[family, row.mouse]
            mouse.loc[i, "ctrl_excess_const"] = ctrl_mouse[baseline, row.mouse]

        mouse.insert(0, "family", family)
        rows.append(mouse)
        rest = mouse[~mouse.mouse.isin(SPECIAL)]
        test = wilcoxon(rest["mean"]) if (rest["mean"] != 0).any() else None
        special = mouse[mouse.mouse.isin(SPECIAL)].set_index("mouse")
        shrink = lambda subject, ratio: abs(special.loc[subject, "resid_new_pp"]) <= ratio * abs(
            special.loc[subject, "resid_const_pp"])
        boot = np.random.default_rng(20261120).choice(rest["mean"].to_numpy(), (2000, len(rest)))
        lo, hi = np.quantile(np.median(boot, axis=1), [.025, .975])
        strict, loose = mouse[mouse.improved], mouse[mouse.improved_loose]
        cn, cb = ctrl[family], ctrl[baseline]
        summaries.append(dict(
            family=family, constant=baseline, total_dNLL=mouse["mean"].sum(),
            c1_improved_mice=f"{int(mouse.improved.sum())}/10: {','.join(strict.mouse) or '-'}",
            c2_median_dNLL_8=rest["mean"].median(),
            c2_wilcoxon_p=test.pvalue if test else np.nan,
            c2_pass=bool(test and test.pvalue < .05 and rest["mean"].median() < 0),
            c3_pass=bool(all(special.loc[s, "improved"] and shrink(s, .5) for s in SPECIAL)),
            c4_pass=bool(special.mech.all()),
            c4_detail="; ".join(f"{s}: full {special.loc[s, 'fe_h_full']:.3g}, "
                                f"{int(special.loc[s, 'folds_h_gt'])}/5 folds"
                                for s in SPECIAL),
            c5_ctrl_excess_new=cn.mean(), c5_ctrl_excess_const=cb.mean(),
            c5_const_seed_range=cb.max() - cb.min(),
            c5_pass=bool(cn.mean() - cb.mean() <= cb.max() - cb.min()),
            a2_1_improved_mice=f"{int(mouse.improved_loose.sum())}/10: {','.join(loose.mouse) or '-'}",
            a2_2_sign_count_8=f"{int((rest['mean'] < 0).sum())}/8 improved",
            a2_2_median_ci=f"{rest['mean'].median():.2f} [{lo:.2f}, {hi:.2f}]",
            a2_3_pass=bool(all(special.loc[s, "improved_loose"] and shrink(s, .75) for s in SPECIAL)),
            a2_4_pass=bool(special.mech_loose.all()),
            a2_5_ctrl_change=cn.mean() - cb.mean(),
            a2_5_flag=bool(cn.mean() - cb.mean() > 2 * (cb.max() - cb.min()))))

    per_mouse = pd.concat(rows, ignore_index=True)
    summary = pd.DataFrame(summaries)
    per_mouse.to_csv(directory / "criteria_per_mouse.csv", index=False)
    summary.to_csv(directory / "criteria_summary.csv", index=False)
    pd.set_option("display.width", 250)
    print("\n== per mouse ==\n", per_mouse.round(3).to_string(index=False))
    print("\n== criteria ==\n", summary.round(3).T.to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
