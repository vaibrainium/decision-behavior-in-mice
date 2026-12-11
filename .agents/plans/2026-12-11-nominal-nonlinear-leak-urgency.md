# Plan: Test nonlinear nominal-coherence leak-plus-urgency models
Status: active
Created: 2026-12-11 by Codex
Related reports: (pending)

## Goal
Add and validate two missing all-trial candidates: power-transformed nominal coherence and temporally normalized nominal coherence, each followed by the ordinary leaky accumulator with urgency. Prepare reproducible Hyak tasks and downstream scoring without submitting jobs.

## Context
The current 42-candidate comparison contains nominal-coherence accumulation with leak plus urgency and a power-transformed nominal-coherence standard accumulator, but not the crossed nonlinear-nominal-input plus leak-and-urgency candidates. UGM remains a constrained short-memory leak-plus-urgency variant and is not part of this focused first test.

## Assumptions
- Begin with all-trial fits because the missing cells concern the Figure 5B all-trial candidate set.
- Match the current primary candidate assumptions: variant `L1U1V1Z0G1`, drift variability enabled, fast-guess mixture enabled, and ordinary (not UGM) leak/urgency bounds.
- Fit the full all-trial data plus the same five held-out folds used by the current comparison.
- Do not add these candidates to the canonical 42-model figure until fits have completed and scores pass validation.

## Steps
- [x] 1. Audit the current fit-task, split, folder, and scoring conventions for all-trial candidates.
- [x] 2. Add a small, versioned task generator for the two missing combinations without altering the frozen 42-candidate table.
- [x] 3. Generate the versioned task CSV and exact autosubmit command for the author to run on Hyak.
- [x] 4. Verify locally that both candidate configurations construct the intended model and that all expected mouse × split tasks are present.
- [x] 5. Document result-sync and the scoring sequence to run after completion.
- [ ] 6. After results return, score both candidates, compare them with the frozen 42, write a scientific report, and decide whether pulse-only or UGM follow-ups are warranted.

## Out of scope
- Pulse-only fits, no-drift-variability variants, UGM-constrained variants, changing the canonical Figure 5 artwork, or submitting cluster jobs.

## Log
- 2026-12-11: Scope fixed to the two missing all-trial nonlinear nominal-coherence candidates. Cluster submission remains author-run per repository rules.
- 2026-12-11: Added `--nominal_nonlinear_lu` to `scripts/slurm/make_task_table.py` and generated `scripts/slurm/tasks_2026-12-11_nominal_nonlinear_lu.csv` (120 unique tasks: 2 candidates × 10 mice × five CV folds plus full-data fit). Both configurations and their exact nesting of the linear nominal parent passed direct focused tests; `pytest` itself is not installed and was not installed.
- 2026-12-11: Hyak dry run: `python3 scripts/slurm/autosubmit.py --tasks scripts/slurm/tasks_2026-12-11_nominal_nonlinear_lu.csv --state slurm-logs/autosubmit_state_nominal_nonlinear_lu.json --dry_run`. Submission, after inspection, uses the same command without `--dry_run` (or `--watch 10`). No jobs were submitted by the agent.
- 2026-12-11: After completion, sync `fits_joint_nominal_power_leak_urgency/` and `fits_joint_nominal_norm_leak_urgency/`. Then audit completeness/optimizer status and add the two candidates to the isolated evaluation registry before independent full-fit rescoring, BIC calculation, and held-out bits/trial scoring. Do not modify the frozen 42-candidate table before this audit.
