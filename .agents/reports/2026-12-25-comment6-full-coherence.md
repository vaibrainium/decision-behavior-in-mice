# Report: Comment 6 full-coherence checks
Date: 2026-12-25   Agent: Codex   Base commit: 58d55f2
Plan: plans/2026-12-25-comment6-full-coherence.md

## Findings
- VERIFIED. All ten production Comment 2 bundles contain 200 complete repetitions for each exact no-pulse trial ID and match the archived winner fit hashes. Task targets in `valid_data.csv` reproduce 622 errors among 4,529 full-coherence responses. Equal-mouse observed and simulated conditional error rates are 16.27% and 17.92%. Equal-mouse guess attribution among full-coherence errors is 59.36%. The share of all simulated guesses on full-coherence error trials is 16.58%. Across the entire original trial set there were 625.325 expected errors and 412.945 expected guess errors per run. Sources are the `full_coherence_*.csv`, `all_guess_denominators_by_mouse.csv`, and `guess_equal_mouse_summary.csv` exports.
- VERIFIED. Original Figure 5 fold counts and stored scores matched all 2,100 archived fits. Removing programmed ±100% baseline coherence removed 4,529 no-pulse and 1,538 pulse trials and retained 19,426 trials. IDs and fold assignments are stored in `joint_trial_folds.csv`. Reduced train/test hashes are recorded in `fold_counts.csv`.
- VERIFIED. In the fixed-fit check of the five leading archived families, the winner's equal-mouse margin over `power_ugm` changed from +0.000776 to −0.002772 bits/trial with the same CPU scoring settings. `norm_leak_urgency` led the five reduced fixed-fit scores by +0.003496 bits/trial over the original winner. Source is `fixed_reduced_top5_summary.csv`.
- PENDING. The empty production refit folder has no validated full-optimizer refits. All four deliberately short pipeline smoke fits succeeded. Noninteractive SSH to Hyak was rejected. The grid, runbook, and completion collector are ready for the author-run stage. No winner after refitting has been inferred.

## Reproduction
The outputs below live under `dissemination/comment6_full_coherence_2026-12-25/v001`. The bundle reader scopes the NumPy 2 pickle module-name compatibility mapping to production files. It leaves the archived bundles intact.

```bash
.venv/bin/python -m scripts.paper.comment6_fast_guess --output NEW_EMPTY_DIRECTORY
.venv/bin/python -m scripts.ddm.comment6_reduced_cv --prepare
.venv/bin/python -m scripts.ddm.comment6_reduced_cv --rescore-family FAMILY --full-test-set
.venv/bin/python -m scripts.ddm.comment6_reduced_cv --rescore-family FAMILY
.venv/bin/python -m scripts.ddm.comment6_reduced_cv --summarize-fixed
```

The local rescore used `CUDA_VISIBLE_DEVICES=''`, the original 15 simulation repetitions, and held-out seed 12345. Run both rescore commands for each of the five top archived families before summarizing. The 2,100 refits and collection commands are in `RUN_ON_HYAK.md`.
