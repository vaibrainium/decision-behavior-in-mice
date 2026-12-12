# Report: Nonlinear nominal-coherence fit-domain extension
Date: 2026-12-12   Agent: Codex   Commit: commit containing this report
Plan: plans/2026-12-11-nominal-nonlinear-leak-urgency.md

## Question
Can the new power-transformed and normalized nominal-coherence leak-plus-urgency candidates be evaluated in both all-trial and pulse-only fitting domains, with drift variability treated fairly?

## Summary
Yes. A separate 360-task table adds the six missing fixed-pulse-weight candidates without touching the running 120-task table: two all-trial no-`s_v` candidates and four pulse-only candidates spanning mapping × `s_v`. Each family has 10 mice, five domain-specific CV folds, and one full-data fit. No jobs were submitted by the agent.

## Findings
- VERIFIED: all-trial extension comprises power and normalization with `L1U1V0Z0G1`, splits `cv0`–`cv4` plus `all`. Source: `scripts/slurm/tasks_2026-12-12_nominal_nonlinear_domains.csv`; direct pandas audit 2026-12-12.
- VERIFIED: pulse-only extension comprises power and normalization with both `L1U1V1Z0G1` and `L1U1V0Z0G1`, splits `pcv0`–`pcv4` plus `pulse`. Source: same.
- VERIFIED: 360 task outputs are unique; every batch has 60 tasks, 10 mice and six splits. Source: same audit.
- VERIFIED: every task uses nominal matched input and ordinary leak plus urgency. No task enables UGM, a fitted pulse weight, or choice/RT likelihood weighting. Source: task `args` audit.
- VERIFIED: `make_params` constructs both nonlinear mappings with and without `s_v`; no-`s_v` fixes `sv=0`, and neither configuration contains `urgency_ref`. Source: `tests/test_nominal_nonlinear_models.py`, invoked directly because `pytest` is unavailable.
- VERIFIED: the new autosubmit state produces its own lock (`autosubmit.py`, lines 437–440), so this watcher can run beside `autosubmit_state_nominal_nonlinear_lu.json`.

## What didn't work
- Nothing failed. The project environment still lacks `pytest`; focused functions were invoked directly and passed.

## How to reproduce
Generate once, only when the committed table is absent:

```bash
.venv/bin/python -m scripts.slurm.make_task_table --nominal_nonlinear_domains
```

On Hyak, inspect without submission:

```bash
python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-12_nominal_nonlinear_domains.csv \
  --state slurm-logs/autosubmit_state_nominal_nonlinear_domains.json \
  --dry_run
```

After inspection, use the same command with `--watch 10` in a separate background `tmux` session. Expected output directories are encoded in the task table and begin with `fits_joint_nominal_*_leak_urgency_no_sv` or `fits_pulse_nominal_*_leak_urgency`.

## Caveats
- Raw scores are comparable only within the all-trial or pulse-only domain. Do not rank all-trial and pulse-only fits in one likelihood/BIC table.
- Pulse-only fits can specialize to perturbation trials. Their full-fit parameters must be frozen and evaluated on control trials as an out-of-domain adequacy check.
- The normalized pulse-only runtime uses normalized UGM fits only as a timing analog; target models use ordinary leak/urgency bounds.
- Pulse weight is fixed at 1 throughout this table. A shared pulse-weight parameter is reserved for at most one selected winner per domain.

## Open questions and next steps
- [ ] Author runs the Hyak dry run and submits the six batches in the separate state.
- [ ] Audit completion, optimizer status, parameter bounds and fold coverage after sync.
- [ ] Rank within fit domain using held-out scores and independently rescored full-fit BIC/bits.
- [ ] Test frozen control predictions from pulse-only full fits.
- [ ] Select at most one shared-pulse-weight follow-up per domain; do not add time-specific weights initially.
