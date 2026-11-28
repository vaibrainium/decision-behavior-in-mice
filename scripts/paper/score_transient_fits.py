"""Score transient-channel fits with the established pulse-model machinery.

The new family is paired with pulse_norm_ugm_no_sv. Held-out pcv scoring uses
``audit_pulse_choice_rt_score`` (nbins=9); the full pulse fit is separately
scored on control trials by ``choice_g2_control_training``.

Usage:
  OPENBLAS_NUM_THREADS=1 .venv/bin/python -W ignore -m \
    scripts.paper.score_transient_fits --output <new directory>
"""
import argparse
from pathlib import Path

from scripts.ddm import pulse_joint_signatures as pjs

NEW = {"pulse_norm_transient_no_sv":
       ("fits_pulse_norm_transient_ugm", "L1U1V0Z0G1")}
PAIRS = {"pulse_norm_transient_no_sv": "pulse_norm_ugm_no_sv"}

pjs.PULSE_ONLY_FAMILIES.update(NEW)
pjs.OPTIONS.update({f: dict(ugm=True, front_end="norm_transient") for f in NEW})


if __name__ == "__main__":
    from scripts.paper.audit_pulse_choice_rt_score import run as run_heldout
    from scripts.paper.choice_g2_control_training import run as run_control

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--seeds", type=int, nargs="+",
                    default=[12345, 23456, 34567, 45678, 56789])
    args = ap.parse_args()
    families = list(NEW) + list(PAIRS.values())
    args.output.mkdir(parents=True, exist_ok=False)
    run_heldout(args.output / "heldout", families, args.seeds)
    run_control(args.output / "control", families, args.seeds)
