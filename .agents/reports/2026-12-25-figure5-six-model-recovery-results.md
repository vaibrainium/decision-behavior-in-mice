# Report: Figure 5 six-model recovery primary results
Date: 2026-12-25   Agent: Codex   Analysis code commit: 87a7380
Plan: plans/2026-12-22-figure5-six-model-recovery.md

## Question
How often does the generating family win on independent simulated test outcomes, and how accurately do the self-refits recover leak and urgency?

## Findings
- VERIFIED. The validator accepted 720 finite successful fits across 120 paired datasets. The generating family won 41/120 comparisons, with no exact top-score ties. Exact recovery was 6/20 for Power L+U, 4/20 for Power U, 6/20 for Power L, 11/20 for Linear L+U, 8/20 for Power UGM, and 6/20 for Norm L. Power L+U was recovered on both replicates for two mice, one replicate for two mice, and neither for six. Sources are `dataset_winners.csv`, `ranked_candidate_scores.csv`, and `mouse_recovery_rates.csv`.
- VERIFIED. Under Power L+U generation, Linear L+U was the most common alternative (5/20). On those five pairs it led by an average 0.00663 bits/trial. The full model won 7/20 sets generated without leak and 6/20 generated without urgency. Sources are `frequent_confusion_score_gaps.csv` and `absent_component_summary.csv`.
- VERIFIED. Power L+U leak bias was +0.208 s⁻¹ (95% mouse BCa 0.093 to 0.427) with mean absolute error 0.290 s⁻¹. Urgency bias was +0.019 s⁻¹ (95% mouse BCa −0.060 to 0.054) with mean absolute error 0.074 s⁻¹. No self-refit estimate of either parameter was within 1% of its allowed range. For Power UGM, leak and urgency were near a bound in 11/20 and 14/20 self-refits, respectively. Its urgency scaling differs. Source is `leak_urgency_parameter_summary.csv`.
- EXPLORATORY. Power L+U error correlation was −0.03 across the 20 pairs and −0.75 after averaging the two replicates within each mouse. The latter was +0.03 with PSUIM10 omitted. This is an influence check and the full-sample values are retained. Source is `leak_urgency_error_tradeoff.csv`. To reproduce the omission check, read `leak_urgency_parameter_recovery.csv`, filter to Power L+U, pivot the mean `error` by `mouse` and `parameter`, drop the PSUIM10 row and correlate the columns.

## How to reproduce
The tables above are under `dissemination/figure5_model_recovery_2026-12-22/v001/`.

```bash
.venv/bin/python -m scripts.ddm.figure5_model_recovery --validate-fits
MPLBACKEND=Agg .venv/bin/python -m scripts.ddm.figure5_model_recovery_results \
  --output dissemination/figure5_model_recovery_2026-12-22/v001
```

The aggregation requires a new output path if v001 already exists.

## Completed profiles
All 98 profile fits were successful and finite. Each 49-point grid had matching trial counts and dataset checksums to its unrestricted PSUIM10 self-refit. The fitted fixed parameters matched the saved grid values. Sources are `leak_urgency_profile_grid.csv`, `leak_urgency_profile_summary.csv` and the interpretation in `RESULTS_READY_SUMMARY.md` under `dissemination/figure5_model_recovery_2026-12-22/v002/`.

```bash
MPLBACKEND=Agg .venv/bin/python -m scripts.ddm.figure5_model_recovery_results \
  --profile-fits ddm/recovery_figure5_six_profiles_2026-12-22_v1 \
  --output dissemination/figure5_model_recovery_2026-12-22/v002
```

## Caveats and next step
The estimates apply to the tested stimuli and generating parameters, with two simulated pairs per mouse and family. Bootstrap intervals use mouse-level averages. These profiles are stress cases selected for large recovery errors. The fixed grid achieved lower training NLL than the unrestricted fit on both datasets, so optimizer or simulation variability may contribute to the measured profile shape. A stronger identifiability claim would require profiling more mice and checking the best grid solutions with unrestricted restarts under matched simulation settings.
