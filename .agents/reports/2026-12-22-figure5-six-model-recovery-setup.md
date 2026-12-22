# Report: Figure 5 six-model recovery setup
Date: 2026-12-22   Agent: Codex   Commit: ac440b8
Plan: plans/2026-12-22-figure5-six-model-recovery.md

## Question
How can the six specified Figure 5 families be recovered from paired synthetic train/test data without repeating the earlier cross-GPU pairing error, and how will leak/urgency recovery be assessed separately?

## Summary
The complete staged workflow is implemented but the GPU refits have not yet been launched. All 60 source full-data fits and the exact 25,493-trial input population pass audit. All 120 synthetic train/test pairs were generated once on CPU, independently eligibility-filtered, checksummed, and finalized. The 720-refit grid, result aggregation, and conditional 98-fit lambda-by-urgency profile workflow are ready for a user-authorized Hyak launch.

## Findings
- VERIFIED: The exact input has 25,493 unique `agg_code` trial IDs from 10 mice; per-mouse counts are DBM12 1,700, DBM13 719, DBM14 829, DBM15 1,095, DBM5 2,646, DBM6 3,217, PSUIM10 425, PSUIM5 2,184, PSUIM6 5,843, PSUIM7 6,835. Source: `dissemination/figure5_model_recovery_2026-12-22/setup_v001/fit_input_audit.json`, command `.venv/bin/python -m scripts.ddm.figure5_model_recovery --audit`.
- VERIFIED: All 60 required saved full-data fits exist and report success: 10 per registered family. Ordinary leak/urgency bounds come from `make_params`; `power_ugm` uses its separate normalized urgency and restricted leak bounds. Source: the same fit audit and `scripts/ddm/figure5_model_recovery.py`.
- VERIFIED: 120 CPU-generated pair files plus sidecars were finalized under `/mnt/data/processed/ddm/recovery_datasets_figure5_six_2026-12-22_v1` (6.6 MB). The copied machine-readable manifest is `dissemination/figure5_model_recovery_2026-12-22/setup_v001/synthetic_dataset_manifest.json`.
- VERIFIED: The DBM12 `power_leak_urgency` replicate-0 pair retained 1,532/1,700 train and 1,542/1,700 test responses after applying the common response eligibility rule once per independent simulation. Regeneration produced the same content digest `b272c3858f0e8961...`. All six saved candidate parameterizations produced finite held-out NLLs on its identical test trials. Source: direct smoke commands recorded in the plan log; code in `scripts/ddm/figure5_model_recovery.py`.
- VERIFIED: The tracked primary table has 720 unique outputs (6 generators x 6 candidates x 10 mice x 2 replicates). Primary and final-profile aggregations completed on temporary mock fit records tied to the real pair manifest. Source: `scripts/slurm/tasks_2026-12-22_figure5_recovery.csv`; commands `python3 scripts/slurm/make_figure5_recovery_tasks.py --check` and `.venv/bin/python -m scripts.ddm.figure5_model_recovery_results ...`.

## What didn't work
- The system Python lacks `omegaconf` and has a NumPy/pandas ABI mismatch; the project `.venv` works and was used instead.
- The project `.venv` does not include pytest, so pytest was not installed. Direct contract checks, deterministic regeneration, compilation, shell syntax checks, and end-to-end mock aggregation were used.
- Initial Hyak smoke array 44555768 failed before fitting (all 12 tasks, exit 2): `fit_mouse_ddm.slurm` supplied historical `--job_id`, but the new drivers initially accepted only `--job-id`. The corrective commit adds both aliases. The first check job also exposed that `compute/walkerlab` is invalid; recovery utility jobs now use the known `ckpt-all/walkerlab` allocation.

## How to reproduce
Follow `dissemination/figure5_model_recovery_2026-12-22/setup_v001/RUN_ON_HYAK.md`. The source datasets are generated with `.venv/bin/python -m scripts.ddm.figure5_model_recovery --generate-all`; task-table validation is `python3 scripts/slurm/make_figure5_recovery_tasks.py --check`.

## Caveats
No recovery rate, confusion matrix, or parameter-recovery conclusion exists yet. Those numbers must not be inferred from smoke or mock outputs. The planned inference is conditional on the observed ten-mouse stimulus schedules, saved full-data parameter values, two pair replicates, and registered simulation settings.

## Open questions and next steps
- [ ] Push the committed setup and the 120-pair input directory to Hyak.
- [ ] Run and validate the 12-fit smoke (all six candidates on one ordinary L+U and one UGM pair).
- [ ] Launch, monitor, and validate all 720 primary fits.
- [ ] Aggregate primary results, freeze the representative profile selection, run 98 profile fits, and write the final scientific report.
