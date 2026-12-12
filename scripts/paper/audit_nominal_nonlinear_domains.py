"""Audit and preliminarily rank nonlinear nominal-coherence leak+urgency fits.

This analysis uses stored held-out test NLLs (fixed independent evaluation seed from fit_mouse_ddm).  It converts the
same held-out scores to the equal-mouse bits/trial definition used in Figure 5.  Stored full-fit NLL is retained only
for a clearly labeled provisional BIC; when an independent-rescore table is supplied, the script also constructs the
final extended BIC rankings.  All-trial and pulse-only domains are never pooled.
"""

from __future__ import annotations

import argparse
import json
import math
import pickle
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from config import dir_config
from scripts.ddm.fit_mouse_ddm import make_params
from scripts.ddm.pulse_joint_signatures import NOMINAL_NONLINEAR_FAMILIES, NOMINAL_NONLINEAR_PULSE_FAMILIES, OPTIONS


DDM = Path(dir_config.data.processed) / "ddm"
NEW = {**NOMINAL_NONLINEAR_FAMILIES, **NOMINAL_NONLINEAR_PULSE_FAMILIES}
REFERENCES = {
    "power_leak_urgency": ("fits_joint_power_integrators", "L1U1V1Z0G1", "joint"),
    "nominal_leak_urgency": ("fits_joint_nominal_integrators", "L1U1V1Z0G1", "joint"),
    "pulse_norm_ugm_no_sv": ("fits_pulse_norm_ugm", "L1U1V0Z0G1", "pulse_only"),
    "pulse_linear_leak_urgency": ("fits_pulse_linear_integrators", "L1U1V1Z0G1", "pulse_only"),
}
COMPARISONS = [
    ("nominal_norm_leak_urgency", "power_leak_urgency"),
    ("pulse_nominal_norm_leak_urgency_no_sv", "pulse_norm_ugm_no_sv"),
    ("pulse_nominal_norm_leak_urgency_no_sv", "pulse_linear_leak_urgency"),
]


def definition(family: str) -> tuple[str, str, str, str, list[str]]:
    if family in NEW:
        folder, variant = NEW[family]
        pulse = family in NOMINAL_NONLINEAR_PULSE_FAMILIES
        return folder, variant, "pulse_only" if pulse else "joint", "pulse" if pulse else "all", [f"{'pcv' if pulse else 'cv'}{k}" for k in range(5)]
    folder, variant, domain = REFERENCES[family]
    pulse = domain == "pulse_only"
    return folder, variant, domain, "pulse" if pulse else "all", [f"{'pcv' if pulse else 'cv'}{k}" for k in range(5)]


def load(family: str) -> tuple[pd.DataFrame, list[dict]]:
    folder, variant, _, _, _ = definition(family)
    raw = []
    for path in sorted((DDM / folder).glob(f"*_{variant}_*.pkl")):
        with path.open("rb") as handle:
            raw.append(pickle.load(handle))
    rows = [{k: r.get(k) for k in ("mouse", "split", "train_nll", "test_nll", "n_train", "n_test", "success", "n_iterations",
                                               "max_iterations", "fit_seconds", "free_parameters", "parameters", "likelihood_params",
                                               "front_end", "nominal_input", "nominal_matched", "ugm", "guess_model")} for r in raw]
    return pd.DataFrame(rows), raw


def bound_audit(family: str, frame: pd.DataFrame) -> tuple[int, str]:
    if family not in NEW:
        return 0, ""
    opt = OPTIONS[family]
    _, variant, _, _, _ = definition(family)
    free, _ = make_params(variant, guess_model="fast_only", front_end=opt["front_end"], nominal_input=True, nominal_matched=True)
    flags = []
    for r in frame.itertuples():
        for key in r.free_parameters:
            lo, hi = free[key].lower_bound, free[key].upper_bound
            value = r.parameters[key]
            tolerance = 0.01 * (hi - lo)
            if value <= lo + tolerance:
                flags.append((r.mouse, r.split, key, "lo"))
            elif value >= hi - tolerance:
                flags.append((r.mouse, r.split, key, "hi"))
    counts = Counter((key, side) for _, _, key, side in flags)
    text = "; ".join(f"{key}:{side} x{n}" for (key, side), n in sorted(counts.items()))
    return len({(mouse, split) for mouse, split, _, _ in flags}), text


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--frozen-ic", type=Path, default=Path("dissemination/figures/qc/model_ic_summary_2026-11-12_rescored.csv"))
    parser.add_argument("--frozen-per-mouse", type=Path,
                        default=Path("dissemination/figures/qc/model_ic_per_mouse_2026-11-12_rescored.csv"))
    parser.add_argument("--rescored", type=Path, help="Independent full-fit rescores from scripts.ddm.rescore_fits")
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(f"refusing to overwrite {args.output}")
    args.output.mkdir(parents=True)

    families = list(NEW) + list(REFERENCES)
    frames = {}
    audit_rows, score_rows, per_mouse, parameter_rows = [], [], [], []
    for family in families:
        folder, variant, domain, full_split, folds = definition(family)
        frame, raw = load(family)
        frames[family] = frame
        cv = frame[frame.split.isin(folds)]
        heldout = cv.groupby("mouse").agg(heldout_nll=("test_nll", "sum"), n_heldout=("n_test", "sum"))
        full = frame[frame.split == full_split].set_index("mouse")
        bic = 2 * full.train_nll + full.apply(lambda r: len(r.free_parameters) * np.log(r.n_train), axis=1)
        for mouse in heldout.index:
            row = {"family": family, "domain": domain, "mouse": mouse, "heldout_nll": heldout.loc[mouse, "heldout_nll"],
                   "n_heldout": int(heldout.loc[mouse, "n_heldout"]), "bic_stored": bic.loc[mouse]}
            if domain == "pulse_only":
                # The full pulse-only fit stores its untouched control trials as the test set.  These scores are
                # predictive checks because the parameters were estimated from pulse trials only.
                row.update(control_test_nll=float(full.loc[mouse, "test_nll"]),
                           n_control_test=int(full.loc[mouse, "n_test"]))
            per_mouse.append(row)
        score_rows.append({"family": family, "domain": domain, "k": len(full.free_parameters.iloc[0]), "n_mice": len(full),
                           "n_heldout": int(heldout.n_heldout.sum()), "heldout_nll": heldout.heldout_nll.sum(),
                           "bic_stored_provisional": bic.sum()})
        bound_fits, bounds = bound_audit(family, frame)
        expected = {(mouse, split) for mouse in frame.mouse.unique() for split in [*folds, full_split]}
        observed = set(zip(frame.mouse, frame.split))
        audit_rows.append({"family": family, "domain": domain, "folder": folder, "variant": variant, "n_files": len(frame),
                           "n_mice": frame.mouse.nunique(), "missing": len(expected - observed), "duplicates": int(frame.duplicated(["mouse", "split"]).sum()),
                           "failed": int((~frame.success.astype(bool)).sum()), "iteration_cap": int((frame.n_iterations >= frame.max_iterations).sum()),
                           "nonfinite": int(sum(not math.isfinite(x) for x in frame.train_nll) + sum(not math.isfinite(x) for x in cv.test_nll)),
                           "bound_fits": bound_fits, "bounds": bounds})
        if family in NEW:
            for r in raw:
                if r["split"] == full_split:
                    parameter_rows.append({"family": family, "domain": domain, "mouse": r["mouse"], **r["parameters"]})

    audit = pd.DataFrame(audit_rows)
    scores = pd.DataFrame(score_rows)
    per_mouse = pd.DataFrame(per_mouse)
    per_mouse["heldout_bits_per_trial"] = -per_mouse.heldout_nll / (per_mouse.n_heldout * np.log(2))
    control = per_mouse.loc[per_mouse.domain.eq("pulse_only")].dropna(subset=["control_test_nll"]).copy()
    control["control_bits_per_trial"] = -control.control_test_nll / (control.n_control_test * np.log(2))
    control_summary = control.groupby("family", as_index=False).agg(
        n_mice=("mouse", "nunique"), n_control_total=("n_control_test", "sum"),
        total_control_nll=("control_test_nll", "sum"), mean_control_bits_per_trial=("control_bits_per_trial", "mean"),
        median_control_bits_per_trial=("control_bits_per_trial", "median"),
    ).sort_values("mean_control_bits_per_trial", ascending=False)
    control_pivot = control.pivot(index="mouse", columns="family", values="control_bits_per_trial")
    control_delta = control_pivot["pulse_nominal_norm_leak_urgency_no_sv"] - control_pivot["pulse_norm_ugm_no_sv"]
    control_comparison = pd.DataFrame([{
        "candidate": "pulse_nominal_norm_leak_urgency_no_sv", "reference": "pulse_norm_ugm_no_sv",
        "definition": "candidate minus reference control bits/trial; positive favors candidate",
        "mean_delta_bits_per_trial": control_delta.mean(), "median_delta_bits_per_trial": control_delta.median(),
        "mice_better": int((control_delta > 0).sum()), "n_mice": len(control_delta),
        "wilcoxon_two_sided_p": wilcoxon(control_delta, alternative="two-sided", method="exact").pvalue,
    }])
    for domain in scores.domain.unique():
        idx = scores.domain == domain
        scores.loc[idx, "rank_heldout_selected"] = scores.loc[idx, "heldout_nll"].rank(method="min")
        scores.loc[idx, "delta_heldout_selected"] = scores.loc[idx, "heldout_nll"] - scores.loc[idx, "heldout_nll"].min()
        scores.loc[idx, "rank_bic_stored_selected"] = scores.loc[idx, "bic_stored_provisional"].rank(method="min")
        scores.loc[idx, "delta_bic_stored_selected"] = scores.loc[idx, "bic_stored_provisional"] - scores.loc[idx, "bic_stored_provisional"].min()

    comparison_rows = []
    pivot = per_mouse.pivot(index="mouse", columns="family", values="heldout_nll")
    for candidate, reference in COMPARISONS:
        delta = pivot[candidate] - pivot[reference]
        comparison_rows.append({"candidate": candidate, "reference": reference, "definition": "candidate minus reference; negative favors candidate",
                                "sum_delta_nll": delta.sum(), "mean_delta_nll": delta.mean(), "median_delta_nll": delta.median(),
                                "mice_better": int((delta < 0).sum()), "n_mice": len(delta),
                                "wilcoxon_two_sided_p": wilcoxon(delta, alternative="two-sided", method="exact").pvalue})

    frozen = pd.read_csv(args.frozen_ic)
    extended_rows = []
    for domain, kind in (("joint", "joint"), ("pulse_only", "pulse_only")):
        old = frozen[(frozen.kind == kind) & frozen.heldout.notna()][["family", "heldout"]].rename(columns={"heldout": "heldout_nll"})
        new = scores[(scores.domain == domain) & scores.family.isin(NEW)][["family", "heldout_nll"]]
        extended = pd.concat([old, new], ignore_index=True)
        extended["domain"] = domain
        extended["rank_heldout"] = extended.heldout_nll.rank(method="min").astype(int)
        extended["delta_heldout"] = extended.heldout_nll - extended.heldout_nll.min()
        extended_rows.append(extended.sort_values("rank_heldout"))

    # Figure 5 uses an equal-mouse mean of within-mouse held-out log likelihood in bits/trial.  This is a unit
    # conversion of the fitted held-out likelihood, not the separate simulation-based choice/RT information score.
    frozen_mouse = pd.read_csv(args.frozen_per_mouse)
    extended_bits_rows = []
    for domain, kind in (("joint", "joint"), ("pulse_only", "pulse_only")):
        old = frozen_mouse.loc[
            frozen_mouse.kind.eq(kind), ["family", "mouse", "heldout_nll", "n_heldout"]
        ].copy()
        new = per_mouse.loc[
            per_mouse.domain.eq(domain) & per_mouse.family.isin(NEW),
            ["family", "mouse", "heldout_nll", "n_heldout"],
        ].copy()
        combined = pd.concat([old, new], ignore_index=True)
        assert not combined.duplicated(["family", "mouse"]).any()
        combined["heldout_bits_per_trial"] = -combined.heldout_nll / (combined.n_heldout * np.log(2))
        grouped = combined.groupby("family", as_index=False).agg(
            n_mice=("mouse", "nunique"),
            n_test_total=("n_heldout", "sum"),
            total_heldout_nll=("heldout_nll", "sum"),
            mean_joint_test_bits_per_trial=("heldout_bits_per_trial", "mean"),
        )
        grouped["domain"] = domain
        grouped["rank_bits"] = grouped.mean_joint_test_bits_per_trial.rank(method="min", ascending=False).astype(int)
        grouped["difference_from_best_bits_per_trial"] = (
            grouped.mean_joint_test_bits_per_trial - grouped.mean_joint_test_bits_per_trial.max()
        )
        extended_bits_rows.append(grouped.sort_values("rank_bits"))

    rescored_mouse = pd.DataFrame()
    extended_bic = pd.DataFrame()
    if args.rescored:
        rescored = pd.read_csv(args.rescored)
        expected = set(NEW)
        assert set(rescored.family) == expected
        assert not rescored.duplicated(["family", "mouse", "seed"]).any()
        assert rescored.groupby(["family", "mouse"]).seed.nunique().eq(2).all()
        rescored_mouse = rescored.groupby(["family", "mouse", "split"], as_index=False).agg(
            nll=("nll", "mean"), n_train=("n_train", "first"), k=("k", "first"),
            choice_nll=("choice_nll", "mean"), rt_nll=("rt_nll", "mean"),
            stored_nll=("stored_nll", "first"), seed_sd=("nll", "std"),
        )
        rescored_mouse["bic"] = 2 * rescored_mouse.nll + rescored_mouse.k * np.log(rescored_mouse.n_train)
        rescored_mouse["domain"] = np.where(rescored_mouse.split.eq("all"), "joint", "pulse_only")
        bic_rows = []
        for domain, kind in (("joint", "joint"), ("pulse_only", "pulse_only")):
            old = frozen_mouse.loc[frozen_mouse.kind.eq(kind), ["family", "mouse", "bic"]].copy()
            new = rescored_mouse.loc[rescored_mouse.domain.eq(domain), ["family", "mouse", "bic"]].copy()
            combined = pd.concat([old, new], ignore_index=True)
            assert not combined.duplicated(["family", "mouse"]).any()
            grouped = combined.groupby("family", as_index=False).agg(
                n_mice=("mouse", "nunique"), bic=("bic", "sum")
            )
            grouped["domain"] = domain
            grouped["rank_bic"] = grouped.bic.rank(method="min").astype(int)
            grouped["delta_bic"] = grouped.bic - grouped.bic.min()
            bic_rows.append(grouped.sort_values("rank_bic"))
        extended_bic = pd.concat(bic_rows, ignore_index=True)

    audit.to_csv(args.output / "fit_audit.csv", index=False)
    scores.sort_values(["domain", "heldout_nll"]).to_csv(args.output / "selected_reference_scores.csv", index=False)
    per_mouse.to_csv(args.output / "heldout_per_mouse.csv", index=False)
    control.to_csv(args.output / "pulse_frozen_control_per_mouse.csv", index=False)
    control_summary.to_csv(args.output / "pulse_frozen_control_summary.csv", index=False)
    control_comparison.to_csv(args.output / "pulse_frozen_control_comparison.csv", index=False)
    pd.DataFrame(parameter_rows).to_csv(args.output / "full_fit_parameters.csv", index=False)
    pd.DataFrame(comparison_rows).to_csv(args.output / "subject_comparisons.csv", index=False)
    pd.concat(extended_rows, ignore_index=True).to_csv(args.output / "extended_heldout_ranking.csv", index=False)
    pd.concat(extended_bits_rows, ignore_index=True).to_csv(args.output / "extended_figure5_bits_ranking.csv", index=False)
    if len(rescored_mouse):
        rescored_mouse.to_csv(args.output / "independent_rescore_per_mouse.csv", index=False)
        extended_bic.to_csv(args.output / "extended_bic_ranking.csv", index=False)
    manifest = {"definitions": {f: {"folder": definition(f)[0], "variant": definition(f)[1], "domain": definition(f)[2]} for f in families},
                "heldout": "stored test_nll summed over five fixed folds; independent evaluation seed from fit_mouse_ddm",
                "figure5_bits": "within-mouse -heldout_nll/(n_heldout ln(2)), then equal-mouse mean; higher is better",
                "pulse_frozen_control": "full pulse-only fit test_nll on untouched control trials; within-mouse bits/trial then equal-mouse summary",
                "bic_stored_provisional": "2 * stored full-fit train_nll + k log(n), not independent-rescored; do not use for final ranking",
                "bic_independent": "when --rescored is supplied: mean NLL over two independent seeds per mouse, then 2*NLL+k*ln(n), summed over mice"}
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("\nAUDIT\n", audit.to_string(index=False))
    print("\nSCORES\n", scores.sort_values(["domain", "heldout_nll"]).to_string(index=False))
    print("\nSUBJECT COMPARISONS\n", pd.DataFrame(comparison_rows).to_string(index=False))
    print("\nFIGURE 5 BITS RANKINGS (TOP 10 PER DOMAIN)\n",
          pd.concat([x.head(10) for x in extended_bits_rows]).to_string(index=False))
    if len(extended_bic):
        print("\nINDEPENDENT BIC RANKINGS (TOP 10 PER DOMAIN)\n",
              pd.concat([extended_bic[extended_bic.domain.eq(d)].head(10) for d in ("joint", "pulse_only")]).to_string(index=False))
    print("\n", args.output)


if __name__ == "__main__":
    main()
