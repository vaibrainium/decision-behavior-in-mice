# Plan: Figure 5 six-model recovery
Status: done
Created: 2026-12-22 by Codex
Related reports: reports/2026-10-28-recovery-synthetic-data-mismatch.md; reports/2026-10-29-control-descriptives.md

## Goal
Recover six prespecified Figure 5 model families from paired synthetic train/test data, separately quantify leak and urgency parameter recovery, and produce audited machine-readable results and a manuscript-ready interpretation without modifying frozen Figure 5 outputs.

## Context
The earlier Figure 3 recovery established that synthetic data must be generated once on CPU and checksummed: nominally matched GPU seeds can produce different draws on different GPU models. The exact six full-data fit families and their 10 mouse files have been located under `processed/ddm`. The joint input is `ddm/ddm_inputs_global_ucla_nofreeze.npz` and contains 25,493 responded trials across 10 mice.

## Assumptions
- Each synthetic train and test dataset applies the responded-only eligibility rule independently, once, before any candidate sees it.
- Model selection uses held-out joint choice-plus-RT NLL, converted to bits/trial only for readable score gaps; every candidate for a dataset sees identical eligible trials.
- Two replicate pairs per generator and mouse are the prespecified recovery sample. Mouse-level summaries average the two replicates before cohort intervals.
- A parameter is near a bound within 1% of its allowed range.
- Two-dimensional profiles are conditional diagnostics selected after the primary recovery results; profile dataset selection and grid must be recorded before profile fitting.

## Steps
- [x] 1. Implement a dedicated six-family recovery driver with an immutable family registry, saved-fit audit, exact trial-ID audit, deterministic independent generation/scoring seeds, once-only CPU pair generation, SHA-256 manifests, and candidate-level paired-data assertions.
- [x] 2. Add Python 3.6-compatible Hyak task generation and Slurm entry points for dataset generation, six-candidate smoke tests, 720 full refits, completion validation, and resumable autosubmission.
- [x] 3. Add result aggregation for per-dataset and per-mouse scores, confusion matrices, recovery rates, common-confusion gaps, parameter errors/bias/absolute error/bound contacts, absent-component diagnostics, and leak-urgency error tradeoff.
- [x] 4. Add a conditional two-dimensional leak-by-urgency profile workflow that fixes each grid pair and reoptimizes all remaining parameters for representative power-leak-urgency and power-UGM datasets.
- [x] 5. Verify locally: compile, unit/contract tests, 60-fit audit, exact 25,493 trial audit, deterministic dataset checksum regeneration, and a deliberately small CPU smoke test where feasible.
- [x] 6. Provide explicit Hyak commands and wait for user approval before the expensive cluster launch; validate the six-candidate smoke outputs before launching all 720 refits.
- [x] 7. Follow full fits through completion, select/profile representative datasets only if the prespecified tradeoff diagnostic warrants it, sync results, aggregate, and create plots/settings/audit/manuscript summary in a new versioned dissemination directory.
- [x] 8. Write a traceable report, update `.agents/STATUS.md`, and verify no frozen Figure 5 output changed.

## Out of scope
Changing the Figure 5 candidate set, reinterpreting recovery outside the observed stimulus inputs and fitted parameter values, or adding more synthetic replicates without a separately documented extension.

## Log
- 2026-12-25: Validated all 98 received profile fits against the saved grid, fixed parameters, dataset checksums, and trial counts. Aggregated both 7×7 grids in `dissemination/figure5_model_recovery_2026-12-22/v002/`. The completed profile readout and caveats are recorded in `reports/2026-12-25-figure5-six-model-recovery-results.md`.
- 2026-12-25: Validated all 720 primary fits across 120 paired datasets and archived the primary plots, tables, and summary in `dissemination/figure5_model_recovery_2026-12-22/v001/`. The next unresolved step is the exploratory leak–urgency grid. See `reports/2026-12-25-figure5-six-model-recovery-results.md`.
- 2026-12-24: Author pulled the primary fit folder from Hyak. The local task-table audit found 659 of 720 expected outputs, no empty fit files, and 61 missing outputs. The recovery validator passed for all 659 available fits across 120 pair IDs. Check the Hyak watcher and active queue before retrying any remaining tasks. Full aggregation awaits all 720 fits.
- 2026-12-22: Verified 10 saved `all` fits per family. Exact mappings: power L1U1/L0U1/L1U0 in `fits_joint_power_integrators`; linear L1U1 in `fits_joint_unfreeze_integrators`; restricted power UGM L1U1 in `fits_joint_power_ugm`; normalized L1U0 in `fits_joint_norm_integrators`.
- 2026-12-22: Preserved the earlier recovery safeguard: generate each pair once on CPU and require manifest hashes and trial/response equality before fitting.
- 2026-12-22: Generated and finalized all 120 CPU train/test pairs (6.6 MB). A DBM12 power-leak-urgency pair regenerated to the identical content SHA-256; all six candidate parameterizations gave finite test scores on that pair.
- 2026-12-22: Added the 720-fit task table, smoke/full validators, complete aggregation, and a staged 98-fit (2 families x 7 x 7) fixed-lambda/u profile workflow. End-to-end primary and profile aggregation passed with temporary mock fit records tied to the real dataset manifest.
- 2026-12-22: The repository `.venv` does not contain pytest, so no dependency was installed. Focused contract assertions were exercised directly; every new Python module compiles, both Slurm scripts pass `bash -n`, and `git diff --check` passes.
- 2026-12-22: First Hyak smoke array 44555768 failed uniformly with argparse exit code 2 before fitting: the shared wrapper passes `--job_id`, while the new drivers initially exposed only `--job-id`. Added both spellings and changed recovery check/generation jobs from the invalid `compute/walkerlab` combination to the known `ckpt-all/walkerlab` GPU allocation.
- 2026-12-23: Corrected Hyak smoke array 44556164 completed all 12 fits (six candidates on DBM12 power-leak-urgency and power-UGM replicate-0 pairs; 39 min to 3 h 54 min). Validator 44556169 completed with no stderr and confirmed 12 finite successful fits across exactly two paired synthetic datasets. Full 720-fit autosubmission is now authorized by the smoke gate.
