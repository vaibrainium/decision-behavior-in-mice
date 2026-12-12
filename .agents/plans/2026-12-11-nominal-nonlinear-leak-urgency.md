# Plan: Test nonlinear nominal-coherence leak-plus-urgency models
Status: done
Created: 2026-12-11 by Codex
Related reports: reports/2026-12-12-nominal-nonlinear-domain-results.md

## Goal
Complete a focused fit-domain matrix for power-transformed and temporally normalized nominal coherence followed by ordinary leak plus urgency: all-trial fits with and without drift variability and pulse-only fits with and without drift variability. Prepare reproducible Hyak tasks and downstream scoring without submitting jobs.

## Context
The current 42-candidate comparison contains nominal-coherence accumulation with leak plus urgency and a power-transformed nominal-coherence standard accumulator, but not the crossed nonlinear-nominal-input plus leak-and-urgency candidates. UGM remains a constrained short-memory leak-plus-urgency variant and is not part of this focused first test.

## Assumptions
- Begin with all-trial fits because the missing cells concern the Figure 5B all-trial candidate set.
- Match the current primary candidate assumptions: variant `L1U1V1Z0G1`, drift variability enabled, fast-guess mixture enabled, and ordinary (not UGM) leak/urgency bounds.
- Fit the full all-trial data plus the same five held-out folds used by the current comparison.
- Do not add these candidates to the canonical 42-model figure until fits have completed and scores pass validation.
- The 2026-12-12 extension adds all-trial `L1U1V0Z0G1` and pulse-only `L1U1V{0,1}Z0G1` for both mappings. Pulse weight remains fixed at 1; shared pulse-weight fits are a later selected-winner follow-up.

## Steps
- [x] 1. Audit the current fit-task, split, folder, and scoring conventions for all-trial candidates.
- [x] 2. Add a small, versioned task generator for the two missing combinations without altering the frozen 42-candidate table.
- [x] 3. Generate the versioned task CSV and exact autosubmit command for the author to run on Hyak.
- [x] 4. Verify locally that both candidate configurations construct the intended model and that all expected mouse × split tasks are present.
- [x] 5. Document result-sync and the scoring sequence to run after completion.
- [x] 6. Generate and validate the six-candidate all-trial/pulse-only extension task table without changing or colliding with the running two-candidate table.
- [x] 7. After results return, score candidates within each fit domain, test frozen control predictions from pulse-only fits, compare the all-trial candidates with the frozen 42, and select at most one shared-pulse-weight follow-up per domain.

## Out of scope
- UGM-constrained nominal-input variants, time-specific pulse weights, changing the canonical Figure 5 artwork before scoring, or submitting cluster jobs.

## Log
- 2026-12-11: Scope fixed to the two missing all-trial nonlinear nominal-coherence candidates. Cluster submission remains author-run per repository rules.
- 2026-12-11: Added `--nominal_nonlinear_lu` to `scripts/slurm/make_task_table.py` and generated `scripts/slurm/tasks_2026-12-11_nominal_nonlinear_lu.csv` (120 unique tasks: 2 candidates × 10 mice × five CV folds plus full-data fit). Both configurations and their exact nesting of the linear nominal parent passed direct focused tests; `pytest` itself is not installed and was not installed.
- 2026-12-11: Hyak dry run: `python3 scripts/slurm/autosubmit.py --tasks scripts/slurm/tasks_2026-12-11_nominal_nonlinear_lu.csv --state slurm-logs/autosubmit_state_nominal_nonlinear_lu.json --dry_run`. Submission, after inspection, uses the same command without `--dry_run` (or `--watch 10`). No jobs were submitted by the agent.
- 2026-12-11: After completion, sync `fits_joint_nominal_power_leak_urgency/` and `fits_joint_nominal_norm_leak_urgency/`. Then audit completeness/optimizer status and add the two candidates to the isolated evaluation registry before independent full-fit rescoring, BIC calculation, and held-out bits/trial scoring. Do not modify the frozen 42-candidate table before this audit.
- 2026-12-12: Author expanded the fixed-pulse-weight matrix while the first two fits run: add all-trial no-`s_v` power/norm candidates and pulse-only power/norm candidates with and without `s_v`. These six families may run concurrently in a separate autosubmit state. Shared pulse weighting remains a selected-winner follow-up, not part of this batch.
- 2026-12-12: Added `--nominal_nonlinear_domains` and generated `scripts/slurm/tasks_2026-12-12_nominal_nonlinear_domains.csv`: six batches × 60 tasks = 360 unique outputs. Grid listing, model construction, syntax, split/domain assignments, and exclusion of `--ugm`, `--pulse_weight`, and likelihood weighting all passed. Separate state should be `slurm-logs/autosubmit_state_nominal_nonlinear_domains.json`; `autosubmit.py` derives a separate lock from it, so it can coexist with the first watcher.
- 2026-12-12: All 480 returned fits passed audit. Existing all-trial and pulse-only Figure 5 winners remain unchanged under equal-mouse bits/trial; the best new pulse model is effectively tied but still misses most of the temporal pulse decline. Independent BIC and frozen-control checks completed. No shared-pulse-weight follow-up selected; see `reports/2026-12-12-nominal-nonlinear-domain-results.md`.
