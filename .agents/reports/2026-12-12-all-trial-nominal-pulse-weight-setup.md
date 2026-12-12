# Report: All-trial nominal-coherence pulse-weight setup
Date: 2026-12-12   Agent: Codex   Commit: 10c6cb2
Plan: plans/2026-12-12-all-trial-nominal-pulse-weights.md

## Question
Can the selected all-trial normalized-nominal leak-plus-urgency/no-`s_v` model be extended with shared or early/middle/late pulse weights using an exact nested construction?

## Summary
Yes. The nominal input is now decomposed into a constant baseline-coherence channel plus the logged pulse replacement minus baseline. A shared weight or onset-specific weights recombine these channels before temporal normalization. Unit weights reproduce the existing fixed-weight model exactly. A versioned 120-task Hyak table contains only the approved all-trial shared and onset-specific families; no jobs were submitted.

## Findings
- VERIFIED: Nominal pulse weighting is defined as `baseline + w_stage * (logged replacement - baseline)` on pulse frames; controls have a zero pulse component. Channel recombination precedes the nonlinear front end. Source: `scripts/ddm/fit_mouse_ddm.py`, commit `10c6cb2`.
- VERIFIED: Seven focused direct tests pass, including synthetic reconstruction of the logged sequence, stage-channel assignment, parameter construction, invalid shared-plus-time combination, and opt-in registry paths. Source: `tests/test_nominal_nonlinear_models.py`; command below.
- VERIFIED: On real DBM13 `cv0` test trials, fixed weight, shared weight=1, and all three onset weights=1 each give held-out NLL 152.204883009238 at three simulation repetitions and seed 24680. This checks exact nesting through input construction, temporal normalization, simulation, and QMLE.
- VERIFIED: `scripts/slurm/tasks_2026-12-12_nominal_pulse_weights.csv` has 120 unique outputs: two families × 10 mice × five CV folds plus full-data fit. No target output currently exists. Both command forms report 60 intended jobs under `--list`.
- VERIFIED: Only variant `L1U1V0Z0G1`, all-trial splits, normalized nominal input, ordinary leak/urgency, fast-only guesses, and responded-only data are requested. No UGM, `s_v`, power input, pulse-only split, or likelihood reweighting is present.

## What didn't work
- The pre-existing pulse-weight implementation explicitly rejected nominal inputs and reconstructed a motion-energy-specific no-pulse channel. Reusing it unchanged would have been invalid. The nominal decomposition was implemented separately while retaining the common simulator channel interface.

## How to reproduce
Focused tests and command construction:

```bash
.venv/bin/python -m py_compile scripts/ddm/fit_mouse_ddm.py scripts/ddm/pulse_joint_signatures.py scripts/slurm/make_task_table.py tests/test_nominal_nonlinear_models.py
.venv/bin/python - <<'PY'
import tests.test_nominal_nonlinear_models as t
for name in sorted(n for n in dir(t) if n.startswith('test_')):
    getattr(t, name)()
    print('PASS', name)
PY
```

The task table was generated once with:

```bash
.venv/bin/python -m scripts.slurm.make_task_table --nominal_pulse_weights
```

On Hyak, after updating to commit `10c6cb2`, inspect and then run:

```bash
python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-12_nominal_pulse_weights.csv \
  --state slurm-logs/autosubmit_state_nominal_pulse_weights.json \
  --dry_run

python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-12_nominal_pulse_weights.csv \
  --state slurm-logs/autosubmit_state_nominal_pulse_weights.json \
  --watch 30
```

Results write to:

- `ddm/fits_joint_nominal_norm_leak_urgency_no_sv_pw_shared/`
- `ddm/fits_joint_nominal_norm_leak_urgency_no_sv_pw_per_time/`

After sync, score equal-mouse held-out bits/trial, independently rescored BIC, fitted-weight consistency, and fixed Figure 4 timing predictions. The families are already opt-in registered in `scripts/ddm/pulse_joint_signatures.py` for downstream paths.

## Caveats
- The pulse weight acts before temporal normalization. It is a gain on the nominal pulse replacement, not a post-normalization decision weight.
- UCLA mice have early/middle schedules; the late weight exists only for the six UW mice. Group statements about early/middle/late ordering therefore require matched-support reporting.
- Onset-specific weights are phenomenological and can encode the temporal result directly. Predictive improvement, control/RT adequacy, and mouse-level consistency—not fitted ordering alone—must determine whether they are useful.
- `pytest` is unavailable; focused test functions were executed directly and passed.

## Open questions and next steps
- [ ] Author runs the 120 Hyak tasks and syncs both result folders.
- [ ] Audit all fits and compare fixed, shared, and onset-specific models using held-out equal-mouse bits/trial and independently rescored BIC.
- [ ] Test whether onset weights improve the Figure 4 timing prediction without degrading choice, RT, or controls.
