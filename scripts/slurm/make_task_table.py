"""Task table for scripts/slurm/autosubmit.py: one row per array task (batch, index, mouse, variant, split, output file,
time limit), for the batches of plans/2026-11-06-input-mapping-x-accumulator.md and
plans/2026-11-06-nominal-coherence-joint-fits.md.

Indices come from fit_mouse_ddm.build_grid with each batch's variants and splits, so they are the --job_id the fit
script derives from the array index (JOB_OFFSET 0). Time limits are estimated from finished fits of the same mouse and
variant with the same likelihood and trials (motion-energy joint fits; control-only fits for P1): the slowest of that
mouse's splits, times the 90th-percentile slowdown measured for the input change (front end, nominal input), times
BUFFER, plus OVERHEAD, rounded up to the half hour, between MIN_HOURS and FIRST_MAX_HOURS. autosubmit doubles the
limit for a task that times out.

Run locally (needs the synced fits): python -m scripts.slurm.make_task_table
Writes scripts/slurm/tasks_<date>.csv (a new file per date).

--pulse / --pulse_lu: the pulse-only fits of plans/2026-11-10-pulse-only-fits.md (linear and power, with and without sv,
splits pcv0-pcv4 + pulse): primary and leak+urgency -> scripts/slurm/tasks_2026-11-10_pulse.csv (submitted; keep);
leak only and urgency only -> tasks_2026-11-10_pulse_lu.csv. Time limits (author 2026-11-10: 16 h only
for the fits that needed long before): a task whose earlier counterpart (same mouse, input mapping and accumulator, with
sv, joint fits, slowest split) took more than LONG_HOURS gets 16 h; the others get limit(that runtime).
"""

import datetime
import math
import pickle
from pathlib import Path

import pandas as pd

from config import dir_config
from scripts.ddm.fit_mouse_ddm import build_grid, load_inputs

DDM = Path(dir_config.data.processed) / "ddm"
BUFFER, OVERHEAD, MIN_HOURS, FIRST_MAX_HOURS = 1.5, 0.25, 1.0, 16.0
INTEGRATORS = ["L0U0V1Z0G1", "L1U0V1Z0G1", "L0U1V1Z0G1", "L1U1V1Z0G1"]
JOINT = ["cv0", "cv1", "cv2", "cv3", "cv4", "all"]
CONTROL = ["ccv0", "ccv1", "ccv2", "ccv3", "ccv4", "control"]
# 90th-percentile runtime ratio vs the same fit on linear motion energy, measured 2026-11-06 on the control-only fits:
# fe-norm / fast_only 8.30; nominal_matched C 1.77, E 2.26, ES 2.16. Power law: no finished fits; assumed 2.0 (one
# cheap extra parameter), the timeout retry covers it.
SLOWDOWN = {"norm": 8.3, "power": 2.0, "nominal": {"integrator": 1.77, "E": 2.26, "ES": 2.16}}
# analog: (folder of comparable finished fits, kind) per family
ANALOG = {"integrator": "fits_joint_unfreeze_integrators", "E": "fits_joint_unfreeze_leak20-200", "ES": "fits_joint_unfreeze_es"}

J = "--responded_only --guess_model fast_only --inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --splits cv0 cv1 cv2 cv3 cv4 all --n_reps 15"
N = J + " --nominal_input --nominal_matched"
P = ("--responded_only --guess_model fast_only --front_end power --variants L0U0V1Z0G1 --splits ccv0 ccv1 ccv2 ccv3 ccv4 control "
     "--inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --out_dir ddm/fits_resp_fast_only_fe-power_v2")
NOMINAL_INTEGRATORS = ["L0U0V1Z0G1", "L0U0V0Z0G1", "L1U0V1Z0G1", "L0U1V1Z0G1", "L1U1V1Z0G1"]
# name, priority (lower first), EXTRA_ARGS without --n_reps override handled per split, variants, splits, kind, slowdowns
BATCHES = [
    ("P1_power", 0, P, ["L0U0V1Z0G1"], CONTROL, "integrator", ["power"]),
    ("N4_nominal_power", 1, f"{N} --front_end power --variants L0U0V1Z0G1 --out_dir ddm/fits_joint_nominal_power", ["L0U0V1Z0G1"], JOINT, "integrator", ["nominal", "power"]),
    ("M_power_integrators", 2, f"{J} --front_end power --variants {' '.join(INTEGRATORS)} --out_dir ddm/fits_joint_power_integrators", INTEGRATORS, JOINT, "integrator", ["power"]),
    ("M_power_leak20-200", 2, f"{J} --front_end power --variants L1U0V1Z0G1 --leak_bounds 20 200 --out_dir ddm/fits_joint_power_leak20-200", ["L1U0V1Z0G1"], JOINT, "E", ["power"]),
    ("M_power_es", 2, f"{J} --front_end power --variants L0U0V1Z0G1 --extrema_samples --out_dir ddm/fits_joint_power_es", ["L0U0V1Z0G1"], JOINT, "ES", ["power"]),
    ("M_norm_integrators", 3, f"{J} --front_end norm --variants {' '.join(INTEGRATORS)} --out_dir ddm/fits_joint_norm_integrators", INTEGRATORS, JOINT, "integrator", ["norm"]),
    ("M_norm_leak20-200", 3, f"{J} --front_end norm --variants L1U0V1Z0G1 --leak_bounds 20 200 --out_dir ddm/fits_joint_norm_leak20-200", ["L1U0V1Z0G1"], JOINT, "E", ["norm"]),
    ("M_norm_es", 3, f"{J} --front_end norm --variants L0U0V1Z0G1 --extrema_samples --out_dir ddm/fits_joint_norm_es", ["L0U0V1Z0G1"], JOINT, "ES", ["norm"]),
    ("N1_nominal_integrators", 4, f"{N} --variants {' '.join(NOMINAL_INTEGRATORS)} --out_dir ddm/fits_joint_nominal_integrators", NOMINAL_INTEGRATORS, JOINT, "integrator", ["nominal"]),
    ("N2_nominal_leak20-200", 4, f"{N} --variants L1U0V1Z0G1 --leak_bounds 20 200 --out_dir ddm/fits_joint_nominal_leak20-200", ["L1U0V1Z0G1"], JOINT, "E", ["nominal"]),
    ("N3_nominal_es", 4, f"{N} --variants L0U0V1Z0G1 --extrema_samples --out_dir ddm/fits_joint_nominal_es", ["L0U0V1Z0G1"], JOINT, "ES", ["nominal"]),
]


def fit_hours(folder: str) -> pd.DataFrame:
    rows = []
    for p in (DDM / folder).glob("*.pkl"):
        with open(p, "rb") as f:
            r = pickle.load(f)
        rows.append({"mouse": r["mouse"], "variant": r["variant"], "split": r["split"], "hours": r["fit_seconds"] / 3600})
    return pd.DataFrame(rows)


def limit(hours: float) -> float:
    return min(FIRST_MAX_HOURS, max(MIN_HOURS, math.ceil((hours * BUFFER + OVERHEAD) * 2) / 2))


LONG_HOURS = 4.0
PULSE_SPLITS = ["pcv0", "pcv1", "pcv2", "pcv3", "pcv4", "pulse"]
# Two tables, each with its own autosubmit state: "pulse" (submitted 2026-11-10; do not change its variants or indices)
# and "pulse_lu" (leak only, urgency only; added by the author after the first table was running).
PULSE_TABLES = {
    "pulse": ("PO", ["L0U0V1Z0G1", "L0U0V0Z0G1", "L1U1V1Z0G1", "L1U1V0Z0G1"]),
    "pulse_lu": ("PLU", ["L1U0V1Z0G1", "L1U0V0Z0G1", "L0U1V1Z0G1", "L0U1V0Z0G1"]),
}
PJ = "--responded_only --guess_model fast_only --inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --n_reps 15"


def pulse_batches(prefix, variants):
    """name, priority, args, folder of the earlier joint fits used for the runtime"""
    v, sp = " ".join(variants), " ".join(PULSE_SPLITS)
    return [(f"{prefix}_linear", 0, f"{PJ} --variants {v} --splits {sp} --out_dir ddm/fits_pulse_linear_integrators", "fits_joint_unfreeze_integrators"),
            (f"{prefix}_power", 0, f"{PJ} --front_end power --variants {v} --splits {sp} --out_dir ddm/fits_pulse_power_integrators", "fits_joint_power_integrators")]


def pulse_main(table):
    prefix, variants = PULSE_TABLES[table]
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    rows = []
    for name, prio, args, analog in pulse_batches(prefix, variants):
        prev = fit_hours(analog).groupby(["mouse", "variant"]).hours.max()
        out_dir = args.split("--out_dir ")[1].split()[0]
        for i, job in enumerate(build_grid(inputs, variants, PULSE_SPLITS)):
            with_sv = job["variant"].replace("V0", "V1")  # no-sv: the same accumulator with sv (slower; no power no-sv fits)
            base = prev[(job["mouse"], with_sv)]
            rows.append({"batch": name, "priority": prio, "index": i, **job, "out": f"{out_dir}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                         "est_hours": round(base, 2), "time_hours": FIRST_MAX_HOURS if base > LONG_HOURS else limit(base), "args": args})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name(f"tasks_2026-11-10_{table}.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    df.to_csv(out, index=False)
    long = df[df.time_hours >= FIRST_MAX_HOURS].drop_duplicates(["batch", "mouse", "variant"])
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print("16 h:", ", ".join(f"{r.batch} {r.mouse} {r.variant} (before {r.est_hours} h)" for r in long.itertuples()))
    print(f"\n{len(df)} tasks -> {out}")


# Urgency-gating variant (plan 2026-11-10-ugm-corner-leak-urgency): fit_mouse_ddm --ugm on leak + urgency with and without
# sv, linear and power input, joint fits (cv0-cv4, all) and pulse-only fits (pcv0-pcv4, pulse) -> tasks_2026-11-10_ugm.csv
# (own autosubmit state); norm input appended as UGM_{joint,pulse}_norm. Runtime from the same mouse's joint L1U1V1Z0G1 fit with the same input (slowest split).
UGM_VARIANTS = ["L1U1V1Z0G1", "L1U1V0Z0G1"]
UGM_ARGS = PJ + " --ugm"


def ugm_batches():
    v = " ".join(UGM_VARIANTS)
    joint, pulse = ["cv0", "cv1", "cv2", "cv3", "cv4", "all"], PULSE_SPLITS
    out = []
    for mapping, fe, analog in [("linear", "", "fits_joint_unfreeze_integrators"), ("power", " --front_end power", "fits_joint_power_integrators")]:
        for kind, splits in [("joint", joint), ("pulse", pulse)]:
            out.append((f"UGM_{kind}_{mapping}", 0, f"{UGM_ARGS}{fe} --variants {v} --splits {' '.join(splits)} --out_dir ddm/fits_{kind}_{mapping}_ugm", splits, analog))
    # Normalized input (author 2026-11-10), appended after the first 480 rows so their batch:index never change.
    for kind, splits in [("joint", joint), ("pulse", pulse)]:
        out.append((f"UGM_{kind}_norm", 0, f"{UGM_ARGS} --front_end norm --variants {v} --splits {' '.join(splits)} --out_dir ddm/fits_{kind}_norm_ugm", splits, "fits_joint_norm_integrators"))
    return out


def ugm_main():
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    rows = []
    for name, prio, args, splits, analog in ugm_batches():
        prev = fit_hours(analog).groupby(["mouse", "variant"]).hours.max()
        out_dir = args.split("--out_dir ")[1].split()[0]
        for i, job in enumerate(build_grid(inputs, UGM_VARIANTS, splits)):
            base = prev[(job["mouse"], "L1U1V1Z0G1")]
            rows.append({"batch": name, "priority": prio, "index": i, **job, "out": f"{out_dir}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                         "est_hours": round(base, 2), "time_hours": FIRST_MAX_HOURS if base > LONG_HOURS else limit(base), "args": args})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name("tasks_2026-11-10_ugm.csv")
    if out.exists():  # only appending is allowed: the committed rows must come back unchanged
        old = pd.read_csv(out)
        assert df.head(len(old)).astype(str).reset_index(drop=True).equals(old.astype(str)), f"{out}: existing rows would change; not overwriting"
    df.to_csv(out, index=False)
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print(f"\n{len(df)} tasks -> {out}")


# Early-evidence weighting, pulse-only (plans/2026-11-19-choice-misfit-followup.md): gain decay
# (drift_gain * exp(-gain_decay * t), --time_varying_gain) on the plain integrator, and a signed leak (--signed_leak, leak
# down to -1/s) on the leak integrator, with and without sv, linear input, splits pcv0-pcv4 + pulse. New table and its own
# autosubmit state (earlier tables unchanged). Runtime: the same mouse, variant and split of the finished constant-gain
# pulse-only fits (fits_pulse_linear_integrators); 16 h only where that fit took more than LONG_HOURS.
PULSE_W = [("PW_gain", 0, "--time_varying_gain", ["L0U0V0Z0G1", "L0U0V1Z0G1"], "ddm/fits_pulse_linear_gain_decay"),
           ("PW_signed_leak", 1, "--signed_leak", ["L1U0V0Z0G1", "L1U0V1Z0G1"], "ddm/fits_pulse_linear_signed_leak")]


def pulse_w_main():
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    prev = fit_hours("fits_pulse_linear_integrators").set_index(["mouse", "variant", "split"]).hours
    rows = []
    for name, prio, flag, variants, out_dir in PULSE_W:
        args = f"{PJ} {flag} --variants {' '.join(variants)} --splits {' '.join(PULSE_SPLITS)} --out_dir {out_dir}"
        for i, job in enumerate(build_grid(inputs, variants, PULSE_SPLITS)):
            base = prev[(job["mouse"], job["variant"], job["split"])]
            rows.append({"batch": name, "priority": prio, "index": i, **job, "out": f"{out_dir}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                         "est_hours": round(base, 2), "time_hours": FIRST_MAX_HOURS if base > LONG_HOURS else limit(base), "args": args})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name("tasks_2026-11-19_pulse_w.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    df.to_csv(out, index=False)
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print(f"\n{len(df)} tasks -> {out}")


# Transient channel (plans/2026-11-20-transient-channel.md): norm UGM without sv plus fe_h / fe_tau_h
# (--front_end norm_transient), pulse-only splits, warm-started from the norm UGM no-sv fits so every fit starts at the
# base model (fe_h = 0). New table and its own autosubmit state. Runtime: the same mouse, variant and split of
# fits_pulse_norm_ugm times TRANSIENT_SLOWDOWN (assumed for two extra parameters; no finished fits to measure; the
# timeout retry and the per-generation checkpoint cover it); 16 h only where that fit took more than LONG_HOURS.
TRANSIENT_SLOWDOWN = 1.5


def transient_main():
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    prev = fit_hours("fits_pulse_norm_ugm").set_index(["mouse", "variant", "split"]).hours
    out_dir, variants = "ddm/fits_pulse_norm_transient_ugm", ["L1U1V0Z0G1"]
    args = (f"{PJ} --ugm --front_end norm_transient --warm_start_from ddm/fits_pulse_norm_ugm --variants {' '.join(variants)} "
            f"--splits {' '.join(PULSE_SPLITS)} --out_dir {out_dir}")
    rows = []
    for i, job in enumerate(build_grid(inputs, variants, PULSE_SPLITS)):
        base = prev[(job["mouse"], job["variant"], job["split"])]
        rows.append({"batch": "TR_norm_ugm", "priority": 0, "index": i, **job, "out": f"{out_dir}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                     "est_hours": round(base * TRANSIENT_SLOWDOWN, 2),
                     "time_hours": FIRST_MAX_HOURS if base > LONG_HOURS else limit(base * TRANSIENT_SLOWDOWN), "args": args})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name("tasks_2026-11-21_transient.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    df.to_csv(out, index=False)
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print(f"\n{len(df)} tasks -> {out}")


# Informed fast guesses (plans/2026-11-24-informed-guess-family.md): norm UGM without sv with guess model "informed"
# (fast_only plus guess_w, read_lag), pulse-only splits, warm-started from the norm UGM no-sv fits (guess_w = 0 reproduces
# them exactly). New table and its own autosubmit state; not submitted without the author's go-ahead. Runtime as for the
# transient table (base fit time x INFORMED_SLOWDOWN, assumed for two extra parameters).
INFORMED_SLOWDOWN = 1.5


def informed_main():
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    prev = fit_hours("fits_pulse_norm_ugm").set_index(["mouse", "variant", "split"]).hours
    out_dir, variants = "ddm/fits_pulse_norm_ugm_informed", ["L1U1V0Z0G1"]
    args = (f"{PJ.replace('--guess_model fast_only', '--guess_model informed')} --ugm --front_end norm --warm_start_from ddm/fits_pulse_norm_ugm "
            f"--variants {' '.join(variants)} --splits {' '.join(PULSE_SPLITS)} --out_dir {out_dir}")
    assert "--guess_model informed" in args
    rows = []
    for i, job in enumerate(build_grid(inputs, variants, PULSE_SPLITS)):
        base = prev[(job["mouse"], job["variant"], job["split"])]
        rows.append({"batch": "IG_norm_ugm", "priority": 0, "index": i, **job, "out": f"{out_dir}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                     "est_hours": round(base * INFORMED_SLOWDOWN, 2),
                     "time_hours": FIRST_MAX_HOURS if base > LONG_HOURS else limit(base * INFORMED_SLOWDOWN), "args": args})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name("tasks_2026-11-24_informed.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    df.to_csv(out, index=False)
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print(f"\n{len(df)} tasks -> {out}")


NOMINAL_NONLINEAR_LU_VARIANT = "L1U1V1Z0G1"
NOMINAL_NONLINEAR_LU_SPLITS = ["cv0", "cv1", "cv2", "cv3", "cv4", "all"]
NOMINAL_NONLINEAR_LU_DATE = "2026-12-11"
NOMINAL_NONLINEAR_DOMAIN_DATE = "2026-12-12"
NOMINAL_PULSE_WEIGHT_DATE = "2026-12-12"


def nominal_nonlinear_lu_main():
    """Two missing all-trial cells: nonlinear nominal coherence followed by ordinary leak + urgency.

    These are matched-model extensions, not UGM fits.  Warm starts from the nominal-input parent are exact at
    fe_gamma=1 (power) or fe_beta=0 (normalization).  Keep this table separate from the frozen 2026-11-06 table and
    its autosubmit state.
    """
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    parent = fit_hours("fits_joint_nominal_integrators")
    parent = parent[parent.variant == NOMINAL_NONLINEAR_LU_VARIANT].set_index(["mouse", "split"]).hours
    common = (f"{PJ} --nominal_input --nominal_matched --warm_start_from ddm/fits_joint_nominal_integrators "
              f"--variants {NOMINAL_NONLINEAR_LU_VARIANT} --splits {' '.join(NOMINAL_NONLINEAR_LU_SPLITS)}")
    batches = [
        ("NNLU_power", "power", SLOWDOWN["power"], "ddm/fits_joint_nominal_power_leak_urgency"),
        ("NNLU_norm", "norm", SLOWDOWN["norm"], "ddm/fits_joint_nominal_norm_leak_urgency"),
    ]
    rows = []
    for priority, (name, front_end, slowdown, out_dir) in enumerate(batches):
        args = f"{common} --front_end {front_end} --out_dir {out_dir}"
        grid = build_grid(inputs, [NOMINAL_NONLINEAR_LU_VARIANT], NOMINAL_NONLINEAR_LU_SPLITS)
        for i, job in enumerate(grid):
            base = parent[(job["mouse"], job["split"])]
            rows.append({"batch": name, "priority": priority, "index": i, **job,
                         "out": f"{out_dir}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                         "est_hours": round(base * slowdown, 2), "time_hours": limit(base * slowdown), "args": args})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name(f"tasks_{NOMINAL_NONLINEAR_LU_DATE}_nominal_nonlinear_lu.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    expected = len(batches) * len(NOMINAL_NONLINEAR_LU_SPLITS) * len(set(inputs["subject_id"]))
    assert len(df) == expected and not df.duplicated(["batch", "index"]).any()
    assert set(df.variant) == {NOMINAL_NONLINEAR_LU_VARIANT}
    assert set(df.split) == set(NOMINAL_NONLINEAR_LU_SPLITS)
    df.to_csv(out, index=False)
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print(f"\n{len(df)} tasks -> {out}")


def nominal_nonlinear_domains_main():
    """Complete the fixed-pulse-weight fit-domain matrix around the two 2026-12-11 all-trial fits.

    Adds all-trial no-sv fits and pulse-only fits with/without sv for both nonlinear nominal-coherence mappings.
    The six batches use their own task table and autosubmit state; they do not alter the running NNLU_power/NNLU_norm
    outputs.  Pulse weight remains fixed at one.
    """
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    all_splits, pulse_splits = NOMINAL_NONLINEAR_LU_SPLITS, PULSE_SPLITS
    with_sv, no_sv = "L1U1V1Z0G1", "L1U1V0Z0G1"

    # Conservative runtime analogs.  All-trial no-sv uses the existing nominal L+U/sv runtime before the nonlinear
    # front-end slowdown.  Pulse-only power and norm use the matching mapping/variant/split, then the measured nominal
    # input slowdown.  UGM is used only as a runtime analog for normalized input; target fits do not pass --ugm.
    joint_parent = fit_hours("fits_joint_nominal_integrators")
    joint_parent = joint_parent[joint_parent.variant == with_sv].set_index(["mouse", "split"]).hours
    pulse_power = fit_hours("fits_pulse_power_integrators").set_index(["mouse", "variant", "split"]).hours
    pulse_norm = fit_hours("fits_pulse_norm_ugm").set_index(["mouse", "variant", "split"]).hours
    nominal_factor = SLOWDOWN["nominal"]["integrator"]

    batches = [
        ("NNLU_all_power_no_sv", 0, "power", no_sv, all_splits,
         "ddm/fits_joint_nominal_power_leak_urgency_no_sv", "joint"),
        ("NNLU_all_norm_no_sv", 1, "norm", no_sv, all_splits,
         "ddm/fits_joint_nominal_norm_leak_urgency_no_sv", "joint"),
        ("NNLU_pulse_power_sv", 2, "power", with_sv, pulse_splits,
         "ddm/fits_pulse_nominal_power_leak_urgency", "pulse_power"),
        ("NNLU_pulse_power_no_sv", 3, "power", no_sv, pulse_splits,
         "ddm/fits_pulse_nominal_power_leak_urgency_no_sv", "pulse_power"),
        ("NNLU_pulse_norm_sv", 4, "norm", with_sv, pulse_splits,
         "ddm/fits_pulse_nominal_norm_leak_urgency", "pulse_norm"),
        ("NNLU_pulse_norm_no_sv", 5, "norm", no_sv, pulse_splits,
         "ddm/fits_pulse_nominal_norm_leak_urgency_no_sv", "pulse_norm"),
    ]
    rows = []
    for name, priority, front_end, variant, splits, out_dir, analog in batches:
        args = (f"{PJ} --nominal_input --nominal_matched --variants {variant} --splits {' '.join(splits)} "
                f"--front_end {front_end} --out_dir {out_dir}")
        for index, job in enumerate(build_grid(inputs, [variant], splits)):
            if analog == "joint":
                factor = SLOWDOWN[front_end]
                base = joint_parent[(job["mouse"], job["split"])] * factor
            elif analog == "pulse_power":
                base = pulse_power[(job["mouse"], variant, job["split"])] * nominal_factor
            else:
                base = pulse_norm[(job["mouse"], variant, job["split"])] * nominal_factor
            rows.append({"batch": name, "priority": priority, "index": index, **job,
                         "out": f"{out_dir}/{job['mouse']}_{variant}_{job['split']}.pkl",
                         "est_hours": round(base, 2), "time_hours": limit(base), "args": args})

    df = pd.DataFrame(rows)
    out = Path(__file__).with_name(f"tasks_{NOMINAL_NONLINEAR_DOMAIN_DATE}_nominal_nonlinear_domains.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    assert len(df) == 360 and df.groupby("batch").size().eq(60).all()
    assert not df.duplicated(["batch", "index"]).any() and df.out.is_unique
    assert not df.args.str.contains("--ugm|--pulse_weight|--rt_nllh_weight", regex=True).any()
    df.to_csv(out, index=False)
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print(f"\n{len(df)} tasks -> {out}")


def nominal_pulse_weights_main():
    """All-trial shared and onset-specific pulse weights for one selected nominal model.

    Both extend normalized nominal coherence + ordinary leak/urgency without sv.  The shared model is nested at
    noise_weight=1; the onset-specific model is nested when every available pulse-time weight is one.  Runtime limits
    use the completed fixed-weight fit of the same mouse and split, with conservative factors for added dimensions.
    """
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    variant, splits = "L1U1V0Z0G1", NOMINAL_NONLINEAR_LU_SPLITS
    base_folder = "fits_joint_nominal_norm_leak_urgency_no_sv"
    base = fit_hours(base_folder)
    base = base[base.variant.eq(variant)].set_index(["mouse", "split"]).hours
    common = (f"{PJ} --nominal_input --nominal_matched --front_end norm --variants {variant} "
              f"--splits {' '.join(splits)}")
    batches = [
        ("NNLU_norm_no_sv_pw_shared", 0, "--pulse_weight", 1.5,
         "ddm/fits_joint_nominal_norm_leak_urgency_no_sv_pw_shared",
         f"ddm/{base_folder}"),
        ("NNLU_norm_no_sv_pw_time", 1, "--pulse_time_weights", 2.0,
         "ddm/fits_joint_nominal_norm_leak_urgency_no_sv_pw_per_time",
         f"ddm/fits_joint_nominal_norm_leak_urgency_no_sv_pw_shared ddm/{base_folder}"),
    ]
    rows = []
    for name, priority, flag, runtime_factor, out_dir, warm_dirs in batches:
        args = f"{common} {flag} --warm_start_from {warm_dirs} --out_dir {out_dir}"
        for index, job in enumerate(build_grid(inputs, [variant], splits)):
            estimate = base[(job["mouse"], job["split"])] * runtime_factor
            rows.append({"batch": name, "priority": priority, "index": index, **job,
                         "out": f"{out_dir}/{job['mouse']}_{variant}_{job['split']}.pkl",
                         "est_hours": round(estimate, 2), "time_hours": limit(estimate), "args": args})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name(f"tasks_{NOMINAL_PULSE_WEIGHT_DATE}_nominal_pulse_weights.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    assert len(df) == 120 and df.groupby("batch").size().eq(60).all()
    assert not df.duplicated(["batch", "index"]).any() and df.out.is_unique
    assert set(df.variant) == {variant} and set(df.split) == set(splits)
    assert df[df.batch.str.endswith("shared")].args.str.contains("--pulse_weight").all()
    assert df[df.batch.str.endswith("pw_time")].args.str.contains("--pulse_time_weights").all()
    assert not df.args.str.contains("--ugm|--rt_nllh_weight", regex=True).any()
    df.to_csv(out, index=False)
    print(df.groupby(["batch", "time_hours"]).size().to_string())
    print(f"\n{len(df)} tasks -> {out}")


def main():
    import sys
    if "--nominal_pulse_weights" in sys.argv:
        return nominal_pulse_weights_main()
    if "--nominal_nonlinear_domains" in sys.argv:
        return nominal_nonlinear_domains_main()
    if "--nominal_nonlinear_lu" in sys.argv:
        return nominal_nonlinear_lu_main()
    if "--informed" in sys.argv:
        return informed_main()
    if "--transient" in sys.argv:
        return transient_main()
    if "--ugm" in sys.argv:
        return ugm_main()
    if "--pulse_w" in sys.argv:
        return pulse_w_main()
    for table in PULSE_TABLES:
        if f"--{table}" in sys.argv:
            return pulse_main(table)
    inputs = load_inputs(DDM / "ddm_inputs_global_ucla_nofreeze.npz")
    analogs = {kind: fit_hours(folder).groupby(["mouse", "variant"]).hours.max() for kind, folder in ANALOG.items()}
    ctl = fit_hours("fits_resp_fast_only").query("variant == 'L0U0V1Z0G1'").groupby("mouse").hours.max()  # 15 reps, ccv
    ctl50 = fit_hours("fits_resp_final").query("variant == 'L0U0V1Z0G1' and split == 'control'").set_index("mouse").hours  # 50 reps
    rows = []
    for name, prio, args, variants, splits, kind, changes in BATCHES:
        out_dir = args.split("--out_dir ")[1].split()[0]
        for i, job in enumerate(build_grid(inputs, variants, splits)):
            if name == "P1_power":
                base = ctl50[job["mouse"]] if job["split"] == "control" else ctl[job["mouse"]]
            else:
                a = analogs[kind]
                base = a.get((job["mouse"], job["variant"]), a.xs(job["mouse"], level="mouse").max())  # no-sv etc.: mouse max
            factor = math.prod(SLOWDOWN[c][kind] if c == "nominal" else SLOWDOWN[c] for c in changes)
            extra = " --n_reps 50" if (name == "P1_power" and job["split"] == "control") else ""
            rows.append({"batch": name, "priority": prio, "index": i, **job, "out": f"{out_dir}/{job['mouse']}_{job['variant']}_{job['split']}.pkl",
                         "est_hours": round(base * factor, 2), "time_hours": limit(base * factor), "args": args + extra})
    df = pd.DataFrame(rows)
    out = Path(__file__).with_name(f"tasks_{datetime.date.today():%Y-%m-%d}.csv")
    assert not out.exists(), f"{out} exists; not overwriting"
    df.to_csv(out, index=False)
    print(df.groupby("batch").agg(n=("index", "size"), est_median=("est_hours", "median"), est_max=("est_hours", "max"),
                                  limit_median=("time_hours", "median"), limit_max=("time_hours", "max"),
                                  at_cap=("time_hours", lambda x: int((x >= FIRST_MAX_HOURS).sum()))).round(2).to_string())
    print(f"\n{len(df)} tasks -> {out}")


if __name__ == "__main__":
    main()
