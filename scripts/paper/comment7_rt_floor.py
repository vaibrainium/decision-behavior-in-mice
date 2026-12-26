"""Trial-level fixed-fit prediction check at the Figure 5 response floor."""

import argparse
import json
from pathlib import Path
import zlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch

from scripts.ddm.fast_error_analysis import DDM, JOINT_INPUT, PROCESSED, audit_joint_fit, git_commit, ids_hash, sha256
from scripts.ddm.fit_mouse_ddm import load_inputs, responded_only, select
from scripts.ddm.primacy import make_model
from scripts.ddm.pulse_joint_signatures import model_path
from scripts.paper.figure5_all_trials_bits import load_scores

FAMILY = "power_leak_urgency"
VARIANT = "L1U1V1Z0G1"
SEEDS = (0, 1)
REPS = 30
FLOOR, CUTOFF = .300, 5.
OUT = Path("dissemination/comment7_rt_floor_2026-12-25/v001")
TRIALS = DDM / "comment7_rt_floor_trials_2026-12-25_v1"
FROZEN_TRIALS = Path("dissemination/comment6_full_coherence_2026-12-25/v001/joint_trial_folds.csv")
BIN_LABELS = ("exact_floor", "above_floor_to_310", "310_to_325", "325_to_350", "350_to_400")


def observed():
    x = responded_only(load_inputs(JOINT_INPUT))
    d = pd.DataFrame({
        "trial_id": x["agg_code"], "mouse": x["subject_id"], "site": x["data_source"],
        "scheduled_pulse_type": x["sched_pulse_type"],
        "pulse_status": np.where(x["sched_pulse_type"] == 0, "no pulse", "pulse"),
        "rt": x["rt"], "choice": x["choice"],
    })
    assert d.trial_id.is_unique and len(d) == 25493 and d.mouse.nunique() == 10
    assert d.pulse_status.value_counts().to_dict() == {"no pulse": 14014, "pulse": 11479}
    assert np.isfinite(d.rt).all() and d.rt.between(FLOOR, CUTOFF).all()
    rt = d.rt.to_numpy()
    actual = [np.sum(rt == FLOOR), *(np.sum(rt < t) for t in [.310, .325, .350])]
    assert actual == [0, 301, 514, 862], actual
    _, scores = load_scores()
    archive = scores.loc[scores.family.eq(FAMILY)].set_index("mouse").n_heldout
    assert d.groupby("mouse").size().to_dict() == archive.to_dict()
    frozen = pd.read_csv(FROZEN_TRIALS)
    for column, archived_column in [("trial_id", "trial_id"), ("mouse", "mouse"), ("scheduled_pulse_type", "scheduled_pulse")]:
        np.testing.assert_array_equal(d[column], frozen[archived_column])
    # Independently verify the choices and saved timestamps against the response archive.
    valid_path = PROCESSED / "valid_data.csv"
    valid = pd.read_csv(valid_path, usecols=["agg_code", "choice", "reaction_time", "subject_id"],
                        float_precision="round_trip").set_index("agg_code", verify_integrity=True).loc[d.trial_id]
    np.testing.assert_array_equal(valid.subject_id, d.mouse)
    np.testing.assert_array_equal(valid.choice, d.choice)
    np.testing.assert_allclose(valid.reaction_time, d.rt, atol=1e-12, rtol=0)
    return x, d


def metadata_path(mouse, seed):
    return TRIALS / f"{mouse}_seed{seed}.json"


def draws_path(mouse, seed):
    return TRIALS / f"{mouse}_seed{seed}.npz"


def run_seed(x, d, seed):
    TRIALS.mkdir(parents=True, exist_ok=True)
    input_hash = sha256(JOINT_INPUT)
    for mouse, m in d.groupby("mouse", sort=True):
        indices = m.index.to_numpy()
        site = m.site.unique().item()
        path = model_path(FAMILY)(mouse)
        fitted = audit_joint_fit(path, mouse, VARIANT, len(m))
        assert fitted["success"] and fitted["censor_at"] == CUTOFF
        assert tuple(fitted["min_rt"]) == (FLOOR, "floor")
        model = make_model(VARIANT, site, fixed_guess_bias=False, responded=True, front_end="power")
        mouse_seed = zlib.crc32(f"{mouse}|{seed}".encode())
        expected = dict(mouse=mouse, seed=seed, mouse_seed=mouse_seed, n_reps=REPS,
                        n_input=len(m), fit_path=str(path), fit_sha256=sha256(path),
                        input_sha256=input_hash, trial_ids_sha256=ids_hash(m.trial_id),
                        device=str(model.simulator.device))
        meta_path, result_path = metadata_path(mouse, seed), draws_path(mouse, seed)
        if meta_path.exists() and result_path.exists():
            old = json.loads(meta_path.read_text())
            assert all(old[k] == value for k, value in expected.items())
            assert sha256(result_path) == old["output_sha256"]
            continue
        data, stimulus = select(x, indices)
        raw = model.simulate(stimulus, fitted["parameters"], n_reps=REPS,
                             seed=mouse_seed, labels=data["condition"])
        mapped = model._map_outcomes(raw)
        model.simulator.clear_cache()
        np.testing.assert_array_equal(raw[["rep", "trial"]], mapped[["rep", "trial"]])
        pre = raw.rt.to_numpy()
        post = mapped.rt.to_numpy()
        responded = mapped.choice.to_numpy() >= 0
        floor_before, floor_after = pre.dtype.type(FLOOR), post.dtype.type(FLOOR)
        floored = responded & (pre < floor_before)
        assert np.all(post[floored] == floor_after)
        np.testing.assert_array_equal(post[responded & ~floored], pre[responded & ~floored])
        assert np.isfinite(post[responded]).all() and np.isinf(post[~responded]).all()
        assert (post[responded] <= post.dtype.type(CUTOFF)).all()
        assert len(raw) == len(m) * REPS
        assert np.array_equal(np.sort(raw.rep * len(m) + raw.trial), np.arange(len(raw)))
        rows = indices[raw.trial.to_numpy()]
        tmp = result_path.with_suffix(".tmp.npz")
        np.savez_compressed(
            tmp, trial_id=d.trial_id.to_numpy(dtype=str)[rows], mouse=d.mouse.to_numpy(dtype=str)[rows],
            site=d.site.to_numpy(dtype=str)[rows], pulse_status=d.pulse_status.to_numpy(dtype=str)[rows],
            scheduled_pulse_type=d.scheduled_pulse_type.to_numpy()[rows],
            seed=np.full(len(raw), seed, dtype=np.int8), repetition=raw.rep.to_numpy(dtype=np.int8),
            rt=post, pre_mapping_rt=pre, responded=responded, moved_to_floor=floored,
            choice=mapped.choice.to_numpy(dtype=np.int8),
        )
        tmp.replace(result_path)
        expected.update(output=str(result_path), output_sha256=sha256(result_path), pre_rt_dtype=str(pre.dtype),
                        rt_dtype=str(post.dtype), represented_floor=float(floor_after))
        meta_path.write_text(json.dumps(expected, indent=2) + "\n")
        print(f"{mouse} seed {seed}: {len(raw)} draws, {responded.sum()} responses, {floored.sum()} moved", flush=True)


def indicators(rt, responded, moved):
    cutoff = rt.dtype.type
    t0, t10, t25, t50, t100 = map(cutoff, [FLOOR, .310, .325, .350, .400])
    values = {
        "below_floor": rt < t0, "exact_floor": rt == t0,
        "above_floor_to_310": (rt > t0) & (rt < t10),
        "310_to_325": (rt >= t10) & (rt < t25),
        "325_to_350": (rt >= t25) & (rt < t50),
        "350_to_400": (rt >= t50) & (rt < t100),
        "within_10ms": (rt >= t0) & (rt < t10),
        "within_25ms": (rt >= t0) & (rt < t25),
        "within_50ms": (rt >= t0) & (rt < t50),
        "moved_to_floor": moved,
    }
    return {name: value & responded for name, value in values.items()}


def counts(d, source, seed, repetitions):
    metrics = indicators(d.rt.to_numpy(), d.responded.to_numpy(), d.moved_to_floor.to_numpy())
    data = d.assign(**metrics, draw=1)
    cols = ["draw", "responded", *metrics]
    rows = []
    for keys in [[], ["mouse"], ["site"], ["pulse_status"], ["site", "pulse_status"], ["mouse", "pulse_status"]]:
        groups = data.groupby(keys, sort=True)[cols].sum().reset_index().to_dict("records") if keys else [data[cols].sum().to_dict()]
        for item in groups:
            n, eligible = int(item["draw"]), int(item["responded"])
            dimensions = {k: item.get(k, "all") for k in ["mouse", "site", "pulse_status"]}
            for name in [*metrics, "nonresponse"]:
                if source == "observed" and name == "moved_to_floor":
                    continue
                count = n - eligible if name == "nonresponse" else int(item[name])
                denominator = n if name == "nonresponse" else eligible
                rows.append(dict(source=source, seed=seed, grouping="+".join(keys) or "overall",
                                 **dimensions, metric=name, count=count, denominator=denominator,
                                 eligible_responses=eligible, all_draws=n, repetitions=repetitions,
                                 expected_count_per_run=count/repetitions,
                                 expected_responses_per_run=eligible/repetitions,
                                 fraction=count/denominator if denominator else np.nan))
    return pd.DataFrame(rows)


def plot(summary, out):
    use = summary[(summary.grouping == "overall") & summary.metric.isin(BIN_LABELS)]
    fig, ax = plt.subplots(figsize=(8.4, 4.2), layout="constrained")
    index = np.arange(len(BIN_LABELS))
    for j, (source, seed, label, color, hatch) in enumerate([
        ("observed", -1, "Observed", ".25", None),
        ("simulation", 0, "Model seed 0", "#0072B2", None),
        ("simulation", 1, "Model seed 1", "#D55E00", "//"),
    ]):
        group = use[(use.source == source) & (use.seed == seed)].set_index("metric").loc[list(BIN_LABELS)]
        positions = index + (j-1)*.25
        values = 100*group.fraction.to_numpy()
        ax.bar(positions, values, width=.24, label=label, color=color, hatch=hatch, edgecolor="black", linewidth=.4)
        if j == 0 and values[0] == 0:
            ax.plot(positions[0], 0, "o", color=color, markersize=4, clip_on=False)
    ax.set_xticks(index, ["Exactly 300", ">300–<310", "310–<325", "325–<350", "350–<400"])
    ax.set(xlabel="Mapped response time (ms)", ylabel="Eligible responses (%)")
    ax.legend(frameon=False)
    with plt.rc_context({"svg.fonttype": "none"}):
        fig.savefig(out / "rt_floor_overlay.svg")
        fig.savefig(out / "rt_floor_overlay.png", dpi=200)
    plt.close(fig)


def collect(d, out):
    out.mkdir(parents=True, exist_ok=False)
    d.to_csv(out / "observed_trials.csv.gz", index=False, float_format="%.17g")
    full = [counts(d.assign(responded=True, moved_to_floor=False), "observed", -1, 1)]
    files = []
    input_hash = sha256(JOINT_INPUT)
    indexed = d.set_index("trial_id")
    for seed in SEEDS:
        parts = []
        for mouse, m in d.groupby("mouse", sort=True):
            p = draws_path(mouse, seed)
            record = json.loads(metadata_path(mouse, seed).read_text())
            assert record["output_sha256"] == sha256(p) and record["input_sha256"] == input_hash
            assert record["fit_sha256"] == sha256(model_path(FAMILY)(mouse))
            with np.load(p, allow_pickle=False) as archive:
                sim = pd.DataFrame({key: archive[key] for key in archive.files})
            assert len(sim) == len(m) * REPS and not sim.duplicated(["trial_id", "repetition"]).any()
            assert set(sim.repetition) == set(range(REPS)) and set(sim.trial_id) == set(m.trial_id)
            assert sim.seed.eq(seed).all()
            for key in ("mouse", "site", "pulse_status", "scheduled_pulse_type"):
                np.testing.assert_array_equal(sim[key], sim.trial_id.map(indexed[key]))
            parts.append(sim)
            files.append(record)
        assert len({part.rt.dtype for part in parts}) == 1
        full.append(counts(pd.concat(parts, ignore_index=True), "simulation", seed, REPS))
    summary = pd.concat(full, ignore_index=True)
    summary.to_csv(out / "rt_floor_counts.csv", index=False)
    plot(summary, out)
    (out / "settings.json").write_text(json.dumps({
        "git_commit_at_run": git_commit(), "script_sha256": sha256(Path(__file__)),
        "simulator_source_sha256": {p: sha256(Path(p)) for p in ["src/ddm/ddm.py", "src/ddm/simulator.py", "scripts/ddm/fit_mouse_ddm.py"]},
        "n_trials": len(d), "trial_ids_sha256": ids_hash(d.trial_id), "window_s": [FLOOR, CUTOFF],
        "input": str(JOINT_INPUT), "input_sha256": input_hash, "files": files,
        "frozen_trial_inventory": str(FROZEN_TRIALS), "frozen_trial_inventory_sha256": sha256(FROZEN_TRIALS),
        "seeds": SEEDS, "repetitions": REPS, "mouse_seed_rule": "CRC32 of mouse|seed, as in the persistence workflow",
        "fixed_fit": True, "torch": torch.__version__,
        "cache_decision": "Fresh joint simulations; older archives either restrict schedules/retain only selected outcomes or omit native pre-mapping RTs.",
        "precision": "Native NPZ RT dtypes preserved. Cutoffs cast to RT dtype, including exact floor. Observed RT uses saved NPZ values.",
        "mapping": "DecisionModel.simulate followed by unchanged DecisionModel._map_outcomes; pre_mapping_rt is after guess assignment and before floor/censor mapping.",
    }, indent=2) + "\n")
    print(summary[summary.grouping.eq("overall")].to_string(index=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=SEEDS)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    x, d = observed()
    print("Observed audit passed: 25,493 responses, threshold counts 0 / 301 / 514 / 862", flush=True)
    if args.seed is not None:
        run_seed(x, d, args.seed)
    if args.collect:
        collect(d, args.output)


if __name__ == "__main__":
    main()
