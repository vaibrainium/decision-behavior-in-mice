# Report: Nonlinear nominal-coherence leak-plus-urgency fit setup
Date: 2026-12-11   Agent: Codex   Commit: commit containing this report
Plan: plans/2026-12-11-nominal-nonlinear-leak-urgency.md

## Question
Can the two missing combinations—power-transformed or temporally normalized programmed coherence followed by ordinary leak plus urgency—be fitted within the existing all-trial framework?

## Summary
Yes. The existing model code supports both combinations without simulator changes. A separate 120-task table is ready for 10 mice, five common held-out folds, and the full-data fit. These are ordinary leak-plus-urgency candidates with drift variability and the fast-guess component, not UGM-constrained fits. No cluster jobs were submitted.

## Findings
- VERIFIED: `make_params("L1U1V1Z0G1", guess_model="fast_only", nominal_input=True, nominal_matched=True, front_end="power")` contains leak, urgency, drift variability, fast guesses, nominal bias, and `fe_gamma`; it has no `urgency_ref`. Source: `tests/test_nominal_nonlinear_models.py`, direct test invocation on 2026-12-11.
- VERIFIED: The corresponding normalized-input configuration contains `fe_beta` and `fe_tau` and has no `urgency_ref`. Source: same test.
- VERIFIED: The power model nests the existing linear nominal model at `fe_gamma=1`; normalization nests it at `fe_beta=0`. Source: same test using `src.ddm.simulator.front_end_numpy`.
- VERIFIED: `scripts/slurm/tasks_2026-12-11_nominal_nonlinear_lu.csv` has 120 unique outputs, with 60 tasks per candidate and 10 mice in each of `cv0`–`cv4` and `all`. Source: direct pandas integrity check on 2026-12-11.
- VERIFIED: Both candidates warm-start from `ddm/fits_joint_nominal_integrators`, so the optimizer begins with an exactly nested parent solution. Source: task-table `args` column and `scripts/ddm/fit_mouse_ddm.py::warm_start_seeds`.

## What didn't work
- The project environment has no `pytest` module. The two focused test functions were imported and run directly; both passed. No package was installed.

## How to reproduce
Generate the task table locally (only if the versioned CSV does not already exist):

```bash
.venv/bin/python -m scripts.slurm.make_task_table --nominal_nonlinear_lu
```

On Hyak, first inspect submissions:

```bash
python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-11_nominal_nonlinear_lu.csv \
  --state slurm-logs/autosubmit_state_nominal_nonlinear_lu.json \
  --dry_run
```

After inspection, run once or monitor until completion by replacing `--dry_run` with `--watch 10`. The agent did not run either submission command.

After completion, sync these two new directories from the cluster processed-data tree:

- `ddm/fits_joint_nominal_power_leak_urgency/`
- `ddm/fits_joint_nominal_norm_leak_urgency/`

Then audit all 120 fits before registering the candidates for independent full-fit rescoring, BIC, and held-out bits/trial.

## Caveats
Normalization is substantially slower; 23 of its 60 first attempts are capped at 16 h based on conservative runtime extrapolation. `autosubmit.py` retries timeouts with a longer limit. These are two targeted missing cells, not a balanced expansion of the entire factorial space.

## Open questions and next steps
- [ ] Author runs the Hyak dry run, checks it, and starts the jobs.
- [ ] Sync and audit all outputs, failures, iteration caps, and parameter bounds.
- [ ] Score held-out likelihood/bits and independently rescored BIC against the frozen 42 candidates.
- [ ] Only if scientifically warranted, consider no-`s_v`, pulse-only, or UGM-constrained versions.
