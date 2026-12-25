"""Refit the frozen Figure 5 grid after removing full programmed baseline coherence."""

import argparse
import json
from pathlib import Path
import pickle

import numpy as np
import pandas as pd

from scripts.ddm import fit_mouse_ddm as fit
from scripts.ddm.fast_error_analysis import DDM, PROCESSED, git_commit, ids_hash, sha256
from scripts.ddm.pulse_joint_signatures import model_path
from scripts.ddm.rescore_fits import inputs
from scripts.paper.comment6_fast_guess import TARGETS
from scripts.paper.figure5_all_trials_bits import load_scores

OUT = Path("dissemination/comment6_full_coherence_2026-12-25/v001")
FOLDER = Path("ddm/fits_comment6_no_full_coherence_2026-12-25_v1")
TASKS = OUT / "refit_tasks.csv"
WINNER = "power_leak_urgency"


def population():
    x = inputs()
    assert len(x["choice"]) == 25493
    targets = pd.read_csv(TARGETS, usecols=["agg_code", "signed_coherence", "subject_id", "choice"])
    targets = targets.set_index("agg_code", verify_integrity=True).loc[x["agg_code"]]
    assert np.array_equal(targets.subject_id, x["subject_id"])
    assert np.array_equal(targets.choice, x["choice"])
    baseline = targets.signed_coherence.to_numpy()
    np.testing.assert_allclose(baseline, 100 * x["signed_coherence"], atol=1e-5, rtol=0)
    keep = np.abs(baseline) != 100
    folds = np.empty(len(keep), dtype=int)
    for mouse in sorted(set(x["subject_id"])):
        rows = np.flatnonzero(x["subject_id"] == mouse)
        folds[rows] = fit.cv_folds(x["condition"][rows], fit.N_FOLDS)
    return x, keep, folds, baseline


def groups(x, keep, folds, mouse, fold):
    selected = x["subject_id"] == mouse
    tr, te = np.flatnonzero(selected & (folds != fold)), np.flatnonzero(selected & (folds == fold))
    return tr, te, tr[keep[tr]], te[keep[te]]


FIT_OPTIONS = ("time_varying_gain", "signed_leak", "fixed_guess_bias", "leak_bounds",
               "drift_gain_max", "front_end", "extrema_samples", "nominal_input",
               "nominal_matched", "pulse_weight", "ugm")


def fit_options(original):
    return {k: original[k] for k in FIT_OPTIONS if k in original}


def specifications(original):
    return fit.make_params(original["variant"], original["guess_model"],
                           n_pulse_times=original.get("n_pulse_times") or 0,
                           **fit_options(original))


def initialization(original, split):
    vectors, records = [], original.get("warm_start_seeds") or []
    for record in records:
        parent = DDM / Path(record["dir"]).name
        path = parent / f"{original['mouse']}_{record['variant']}_{split}.pkl"
        initial = pickle.loads(path.read_bytes())
        assert np.isclose(record["train_nll"], initial["train_nll"], atol=1e-9, rtol=0), path
        params = initial["parameters"]
        vector = []
        for k in original["free_parameters"]:
            if k in params:
                vector.append(params[k])
            elif k.startswith("noise_weight_") and "noise_weight" in params:
                vector.append(params["noise_weight"])
            else:
                vector.append(fit.default_value(k))
        vectors.append(np.asarray(vector))
    return vectors, records


def prepare():
    x, keep, folds, baseline = population()
    ranking, scores = load_scores()
    inventory = pd.DataFrame(dict(trial_id=x["agg_code"], mouse=x["subject_id"], fold=folds,
                                  programmed_baseline_pct=baseline, scheduled_pulse=x["sched_pulse_type"], retained=keep))
    inventory.to_csv(OUT / "joint_trial_folds.csv", index=False)
    counts, jobs, missing = [], [], []
    for mouse in sorted(inventory.mouse.unique()):
        for fold in range(5):
            tr0, te0, tr, te = groups(x, keep, folds, mouse, fold)
            split = f"cv{fold}"
            snapshot = {"mouse": mouse, "split": split}
            for key, rows in [("train_original", tr0), ("test_original", te0), ("train_retained", tr), ("test_retained", te)]:
                snapshot[f"n_{key}"] = len(rows)
                snapshot[f"n_{key}_pulse"] = int((x["sched_pulse_type"][rows] != 0).sum())
                snapshot[f"{key}_ids_sha256"] = ids_hash(x["agg_code"][rows])
            assert np.all(np.abs(baseline[np.r_[tr, te]]) < 100)
            counts.append(snapshot)
            for family in ranking.family:
                full = model_path(family)(mouse)
                path = full.with_name(full.name.replace("_all.pkl", f"_{split}.pkl"))
                if not path.is_file():
                    missing.append(str(path))
                    continue
                original = pickle.loads(path.read_bytes())
                assert original["n_train"] == len(tr0) and original["n_test"] == len(te0), path
                assert original["split"] == split and original["mouse"] == mouse
                assert original["de_tol"] == fit.DE_TOL
                free, _ = specifications(original)
                assert list(free) == original["free_parameters"], path
                if original.get("n_pulse_times"):
                    assert fit.n_pulse_times(x, np.flatnonzero(x["subject_id"] == mouse)) == original["n_pulse_times"]
                try:
                    initialization(original, split)
                except (FileNotFoundError, AssertionError) as exc:
                    missing.append(f"{path}: archived initialization unavailable: {exc}")
                    continue
                hours = max(2., min(24., np.ceil(2.0 * original.get("fit_seconds", 0) / 3600 + 1)))
                job_number = len(jobs)
                shard, index = divmod(job_number, 700)
                jobs.append(dict(snapshot, family=family, index=index, job_number=job_number, batch=f"comment6_reduced_cv_{shard}",
                                 priority=int(ranking.set_index("family").loc[family, "rank"]),
                                 original=str(path.relative_to(PROCESSED)), original_sha256=sha256(path),
                                 variant=original["variant"], archived_test_nll=original["test_nll"],
                                 archived_fit_success=original["success"], archived_fit_seconds=original["fit_seconds"],
                                 fit_options=json.dumps(fit_options(original), sort_keys=True),
                                 likelihood=json.dumps(original["likelihood_params"], sort_keys=True),
                                 n_reps=original["n_reps"], max_iterations=original["max_iterations"],
                                 bounds=json.dumps({k: [v.lower_bound, v.upper_bound] for k, v in free.items()}),
                                 est_hours=hours / 2, time_hours=hours, args=f"--offset {shard * 700}",
                                 out=str(FOLDER / family / f"{mouse}_{original['variant']}_{split}.pkl")))
    pd.DataFrame(counts).to_csv(OUT / "fold_counts.csv", index=False)
    (OUT / "missing_original_inputs.json").write_text(json.dumps(missing, indent=2) + "\n")
    if missing:
        raise RuntimeError(f"{len(missing)} archived inputs unavailable; see missing_original_inputs.json")
    jobs = pd.DataFrame(jobs)
    assert len(jobs) == 2100 and jobs.out.is_unique
    reproduced = jobs.groupby(["family", "mouse"]).archived_test_nll.sum().sort_index()
    expected = scores.set_index(["family", "mouse"]).sort_index().heldout_nll
    np.testing.assert_allclose(reproduced, expected, atol=.0051, rtol=0)
    ranking.to_csv(OUT / "archived_figure5_ranking.csv", index=False)
    jobs.to_csv(TASKS, index=False)
    source_files = [DDM / "ddm_inputs_global_ucla_nofreeze.npz", DDM / "pulse_timing_global.npz", TARGETS]
    (OUT / "cv_settings.json").write_text(json.dumps({
        "base_commit": git_commit(), "n_original": len(keep), "n_retained": int(keep.sum()),
        "original_fold_rule": "fit_mouse_ddm.cv_folds on each mouse's original responded inputs; exclude after splitting",
        "scoring_seed": fit.EVAL_SEED, "folds": 5, "families": 42, "jobs": 2100,
        "input_hashes": {str(path): sha256(path) for path in source_files},
        "fit_driver": "fit_mouse_ddm.run_job with archived optimizer initialization; fit seed 42",
    }, indent=2) + "\n")
    print(f"Audited {len(jobs)} original fits. Trials retained: {keep.sum()}/{len(keep)}.")


def checked_job(row, x, keep, folds):
    path = PROCESSED / row.original
    assert sha256(path) == row.original_sha256
    original = pickle.loads(path.read_bytes())
    tr0, te0, tr, te = groups(x, keep, folds, row.mouse, int(row.split[2:]))
    assert (len(tr), len(te)) == (row.n_train_retained, row.n_test_retained)
    assert ids_hash(x["agg_code"][tr]) == row.train_retained_ids_sha256
    assert ids_hash(x["agg_code"][te]) == row.test_retained_ids_sha256
    return original, te


def fixed_score(row, original, x, te, n_reps=None):
    free, fixed = specifications(original)
    model = fit.MouseDDM(free, fixed, device=fit.DEVICE, likelihood_params=original["likelihood_params"],
                         censor_at=original["censor_at"], min_rt=tuple(original["min_rt"]))
    test, stimulus = fit.select(x, te, nominal=bool(original.get("nominal_input")),
                                pulse_weight=bool(original.get("pulse_weight")),
                                pulse_times=original.get("n_pulse_times") or 0)
    return fit.heldout_nll(model, original["parameters"], test, stimulus, n_reps or original["n_reps"])


def rescore_family(tasks, family, full=False):
    scope = "full" if full else "reduced"
    output = OUT / f"fixed_{scope}_{family}.csv"
    if output.exists():
        raise FileExistsError(output)
    x, keep, folds, _ = population()
    results = []
    use = tasks[tasks.family.eq(family)]
    assert len(use) == 50
    for row in use.itertuples(index=False):
        original, te = checked_job(row, x, keep, folds)
        if full:
            _, te, _, _ = groups(x, keep, folds, row.mouse, int(row.split[2:]))
        nll = fixed_score(row, original, x, te)
        assert np.isfinite(nll)
        results.append(dict(family=family, mouse=row.mouse, fold=row.split, nll=nll, n=len(te),
                            original_sha256=row.original_sha256, test_ids_sha256=ids_hash(x["agg_code"][te]),
                            scoring_seed=fit.EVAL_SEED, n_reps=original["n_reps"], device=str(fit.DEVICE)))
    pd.DataFrame(results).to_csv(output, index=False)


def summarize_fixed():
    ranking, original = load_scores()
    families = ranking.family.head(5).tolist()
    fixed = pd.concat([pd.read_csv(OUT / f"fixed_reduced_{family}.csv") for family in families])
    assert len(fixed) == 250 and not fixed.duplicated(["family", "mouse", "fold"]).any()
    g = fixed.groupby(["family", "mouse"], as_index=False)[["nll", "n"]].sum()
    g["fixed_reduced_bits_per_trial"] = -g.nll / (np.log(2) * g.n)
    g = g.merge(original[["family", "mouse", "heldout_bits_per_trial"]], on=["family", "mouse"], validate="one_to_one")
    g = g.rename(columns={"heldout_bits_per_trial": "archived_bits_per_trial"})
    fixed_full = pd.concat([pd.read_csv(OUT / f"fixed_full_{family}.csv") for family in families])
    assert len(fixed_full) == 250 and not fixed_full.duplicated(["family", "mouse", "fold"]).any()
    full = fixed_full.groupby(["family", "mouse"], as_index=False)[["nll", "n"]].sum()
    full["fixed_full_bits_per_trial"] = -full.nll / (np.log(2) * full.n)
    g = g.merge(full[["family", "mouse", "fixed_full_bits_per_trial"]], on=["family", "mouse"], validate="one_to_one")
    for col in ("archived", "fixed_full", "fixed_reduced"):
        winner = g[g.family.eq(WINNER)].set_index("mouse")[f"{col}_bits_per_trial"]
        g[f"{col}_winner_margin"] = g.mouse.map(winner) - g[f"{col}_bits_per_trial"]
    g.to_csv(OUT / "fixed_reduced_top5_by_mouse.csv", index=False)
    result = g.groupby("family", as_index=False)[[c for c in g if "bits_per_trial" in c or "winner_margin" in c]].mean()
    result["change_in_winner_margin_matched_cpu"] = result.fixed_reduced_winner_margin - result.fixed_full_winner_margin
    result.to_csv(OUT / "fixed_reduced_top5_summary.csv", index=False)
    print(result.to_string(index=False))


def refit(row, smoke=False):
    x, keep, folds, _ = population()
    original, te = checked_job(row, x, keep, folds)
    out = PROCESSED / row.out
    if smoke:
        out = out.parent.parent.with_name(out.parent.parent.name + "_smoke") / row.family / out.name
    fingerprint = dict(original_sha256=row.original_sha256,
                       train_ids_sha256=row.train_retained_ids_sha256,
                       test_ids_sha256=row.test_retained_ids_sha256, family=row.family, smoke=smoke)
    if out.exists():
        prev = pickle.loads(out.read_bytes())
        assert all(prev.get(k) == v for k, v in fingerprint.items()) and prev["success"]
        assert (prev["n_train"], prev["n_test"]) == (row.n_train_retained, row.n_test_retained)
        return
    archived_nll = fixed_score(row, original, x, te, n_reps=1 if smoke else None)
    job = dict(fingerprint, mouse=row.mouse, split=row.split, variant=row.variant,
               original_fit_reduced_test_nll=archived_nll, original_test_nll=row.archived_test_nll)
    result = fit.run_job(
        x, job, out.parent, n_reps=1 if smoke else original["n_reps"],
        max_iterations=1 if smoke else original["max_iterations"],
        guess_model=original["guess_model"], likelihood_params=original["likelihood_params"],
        pulse_time_weights=bool(original.get("n_pulse_times")), keep_rows=keep,
        archived_initialization=initialization(original, row.split), **fit_options(original))
    assert (result["n_train"], result["n_test"]) == (row.n_train_retained, row.n_test_retained)
    if not result["success"] or not np.isfinite(result["test_nll"]):
        raise RuntimeError(f"Fit requires audit: {out}")


def collect(tasks):
    rows, missing = [], []
    for row in tasks.itertuples(index=False):
        p = PROCESSED / row.out
        if not p.is_file():
            missing.append(row.out)
            continue
        d = pickle.loads(p.read_bytes())
        assert d["family"] == row.family and d["mouse"] == row.mouse and d["split"] == row.split
        assert d["original_sha256"] == row.original_sha256 and not d["smoke"]
        assert d["train_ids_sha256"] == row.train_retained_ids_sha256
        assert d["test_ids_sha256"] == row.test_retained_ids_sha256
        assert (d["n_train"], d["n_test"]) == (row.n_train_retained, row.n_test_retained)
        assert (d["n_reps"], d["max_iterations"]) == (row.n_reps, row.max_iterations)
        near_bounds = []
        for key, (low, high) in json.loads(row.bounds).items():
            value = d["parameters"][key]
            if min(value - low, high - value) <= .01 * (high - low):
                near_bounds.append(key)
        rows.append({**row._asdict(), **{key: d[key] for key in [
            "success", "n_iterations", "fit_seconds", "train_nll", "test_nll",
            "original_fit_reduced_test_nll"]},
            "iteration_cap_reached": d["n_iterations"] >= row.max_iterations,
            "near_bound_parameters": ",".join(near_bounds)})
    (OUT / "missing_reduced_fits.json").write_text(json.dumps(missing, indent=2) + "\n")
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "reduced_fold_fit_audit.csv", index=False)
    if missing:
        raise RuntimeError(f"{len(missing)} of 2100 reduced fits pending. See missing_reduced_fits.json.")
    assert frame.success.all() and np.isfinite(frame[["test_nll", "original_fit_reduced_test_nll"]]).all().all()
    scores = []
    for label, nll, n in (("archived", "archived_test_nll", "n_test_original"),
                          ("fixed_reduced", "original_fit_reduced_test_nll", "n_test_retained"),
                          ("refit_reduced", "test_nll", "n_test_retained")):
        g = frame.groupby(["family", "mouse"])[[nll, n]].sum().reset_index()
        g["bits_per_trial"] = -g[nll] / (np.log(2) * g[n])
        scores.append(g.rename(columns={nll: "nll", n: "n"}).assign(analysis=label))
    scores = pd.concat(scores, ignore_index=True)
    scores.to_csv(OUT / "per_mouse_scores.csv", index=False)
    group = scores.groupby(["analysis", "family"], as_index=False).bits_per_trial.mean()
    group["rank"] = group.groupby("analysis").bits_per_trial.rank(ascending=False, method="min")
    group.to_csv(OUT / "group_rankings.csv", index=False)
    paired = scores.pivot(index=["analysis", "mouse"], columns="family", values="bits_per_trial")
    paired = paired.rsub(paired[WINNER], axis=0)
    paired.stack().rename("winner_minus_alternative_bits_per_trial").to_csv(OUT / "winner_paired_margins.csv")
    print(group[group["rank"].le(5)].sort_values(["analysis", "rank"]).to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--job_id", type=int)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--rescore-family")
    parser.add_argument("--full-test-set", action="store_true", help="with --rescore-family, score all original test rows")
    parser.add_argument("--summarize-fixed", action="store_true")
    args = parser.parse_args()
    if args.prepare:
        OUT.mkdir(parents=True, exist_ok=True)
        prepare()
        return
    tasks = pd.read_csv(TASKS)
    if args.collect:
        collect(tasks)
    elif args.summarize_fixed:
        summarize_fixed()
    elif args.rescore_family:
        rescore_family(tasks, args.rescore_family, args.full_test_set)
    elif args.job_id is not None:
        refit(tasks.iloc[args.job_id + args.offset], args.smoke)
    else:
        parser.error("use --prepare, --job_id, or --collect")


if __name__ == "__main__":
    main()
