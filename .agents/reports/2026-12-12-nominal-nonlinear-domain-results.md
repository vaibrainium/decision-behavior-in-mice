# Report: Nonlinear nominal-coherence leak-plus-urgency results
Date: 2026-12-12   Agent: Codex   Commit: 3785cc4
Plan: plans/2026-12-11-nominal-nonlinear-leak-urgency.md

## Question
Do power-transformed or normalized nominal-coherence inputs followed by ordinary leak plus urgency improve all-trial or pulse-only prediction, and do they better reproduce the observed decline in pulse influence over time?

## Summary
All 480 expected Hyak fit files passed completeness and optimizer checks. None of the four new all-trial candidates displaced the existing power-transformed motion-energy leak-plus-urgency model. In the pulse-only domain, normalized nominal coherence plus leak/urgency without drift variability lowered pooled held-out NLL, but was effectively tied with—and slightly behind—the existing normalized UGM/no-`s_v` model under Figure 5's prespecified equal-mouse bits/trial metric. It modestly increased the predicted temporal decline, but still captured only about 20% of the observed slope. Retain the existing Figure 5 winners; include these candidates only in the extended/supplementary comparison. A shared pulse weight is not justified because it cannot supply the missing time dependence.

## Findings
- VERIFIED: Eight families × 10 mice × five CV folds plus one full fit = 480/480 files; no missing files, duplicate mouse/split fits, failed fits, iteration-cap fits, or nonfinite likelihoods. Source: `nominal_nonlinear_domains_2026-12-12_v3/fit_audit.csv`; command below; commit `3785cc4`.
- VERIFIED: All-trial Figure 5 equal-mouse bits/trial remains best for `power_leak_urgency` at -2.229731 bits/trial. The best new candidate, `nominal_norm_leak_urgency_no_sv`, ranks fourth at -2.231624. The independently rescored BIC winner also remains `power_leak_urgency`; the best new candidate ranks tenth with delta BIC 122.31. Source: `nominal_nonlinear_domains_2026-12-12_v3/extended_figure5_bits_ranking.csv` and `extended_bic_ranking.csv`.
- VERIFIED: The new pulse-only `pulse_nominal_norm_leak_urgency_no_sv` has lower pooled held-out NLL than `pulse_norm_ugm_no_sv` (16861.877 versus 16889.942), driven strongly by PSUIM6 (delta NLL -21.16). Across mice it improves in 5/10, median delta NLL -1.14, exact two-sided Wilcoxon p=0.432. Source: `heldout_per_mouse.csv` and `subject_comparisons.csv`.
- VERIFIED: Under Figure 5's equal-mouse definition, the existing `pulse_norm_ugm_no_sv` remains first (-1.540348 bits/trial) and the new candidate is second (-1.540366), a difference of only 0.000018 bits/trial. Treat this as an effective tie, not evidence for replacement. Source: `extended_figure5_bits_ranking.csv`.
- VERIFIED: Independently rescored pulse-only BIC remains best for the simpler `pulse_linear_leak`; the new candidate ranks sixth, delta BIC 105.73. Source: `extended_bic_ranking.csv`.
- VERIFIED: On untouched control trials predicted by pulse-only fits, the new candidate improves control bits/trial in 9/10 mice, but PSUIM10 reverses the equal-mouse mean (mean candidate-minus-UGM -0.0060, median +0.0264 bits/trial; exact Wilcoxon p=0.084). This is suggestive heterogeneity, not a group-level win. Source: `pulse_frozen_control_per_mouse.csv` and `pulse_frozen_control_comparison.csv`.
- VERIFIED: The observed Figure 4 temporal coefficient is -5.4007 coherence-equivalent units/stage. Fixed simulations predict -0.7443 for normalized UGM/no-`s_v` and -1.0904 for the new normalized-nominal leak/urgency model. The new model reduces curve RMSE from 4.4764 to 4.2566 but explains only about 20.2% of the observed slope. Source: `pulse_time_ordinal_2026-11-18/coefficients.csv` and `pulse_model_primacy_nominal_2026-12-12_v1/model_primacy_ranking.csv`.
- VERIFIED: Parameter-bound warnings are frequent for the all-trial normalized model with `s_v` (55/60 fits; normalization beta at its lower edge in 44), indicating frequent collapse toward its nested linear mapping. The selected pulse-only no-`s_v` candidate is less degenerate but still has bound warnings in 14/60 fits. Source: `fit_audit.csv`.

The Wilcoxon values above are descriptive planned contrasts within an exploratory model search and are not multiplicity-corrected; no significance claim should be based on them.

## What didn't work
- Four parallel local independent-rescore workers exceeded container memory; two were killed with exit 137. Completed mouse/seed results were cached, and the killed shards were rerun sequentially with identical settings. The final 160-row table contains all eight families × 10 mice × two seeds.
- A simulation-based choice/RT information decomposition was started, then stopped after confirming it is not Figure 5's bits/trial definition. Figure 5 uses held-out joint NLL converted to equal-mouse bits/trial; the stopped diagnostic is unnecessary for model selection.

## How to reproduce
Fit audit, Figure 5 metric, frozen-control prediction, and independent BIC:

```bash
.venv/bin/python -m scripts.ddm.rescore_fits \
  --cache /mnt/data/processed/ddm/nominal_nonlinear_rescore_cache_2026-12-12 \
  --n_reps 30 --seeds 12345 23456 --tag _nominal_nonlinear \
  --families nominal_power_leak_urgency nominal_power_leak_urgency_no_sv \
    nominal_norm_leak_urgency nominal_norm_leak_urgency_no_sv \
    pulse_nominal_power_leak_urgency pulse_nominal_power_leak_urgency_no_sv \
    pulse_nominal_norm_leak_urgency pulse_nominal_norm_leak_urgency_no_sv

.venv/bin/python -m scripts.paper.audit_nominal_nonlinear_domains \
  --output dissemination/paper_accumulation/draft_2026-11-15/nominal_nonlinear_domains_2026-12-12_v3 \
  --rescored dissemination/figures/qc/rescored_nll_2026-12-12_nominal_nonlinear.csv
```

Fixed Figure 4 timing predictions:

```bash
.venv/bin/python -m scripts.paper.pulse_model_primacy \
  --output dissemination/paper_accumulation/draft_2026-11-15/pulse_model_primacy_nominal_2026-12-12_v1 \
  --phase prepare
.venv/bin/python -m scripts.paper.pulse_model_primacy \
  --output dissemination/paper_accumulation/draft_2026-11-15/pulse_model_primacy_nominal_2026-12-12_v1 \
  --phase simulate --families pulse_norm_ugm_no_sv pulse_nominal_norm_leak_urgency_no_sv \
  --seeds 0 1 --reps 30
.venv/bin/python -m scripts.paper.pulse_model_primacy \
  --output dissemination/paper_accumulation/draft_2026-11-15/pulse_model_primacy_nominal_2026-12-12_v1 \
  --phase analyze --families pulse_norm_ugm_no_sv pulse_nominal_norm_leak_urgency_no_sv \
  --seeds 0 1 --reps 30
```

Inputs are the eight transferred fit folders under `/mnt/data/processed/ddm/`; environment is the repository `.venv`. Four focused registry/model-construction tests were also run directly and passed because `pytest` is unavailable.

## Caveats
- N=10 mice; fit and control-prediction effects are heterogeneous and one small-data mouse can materially affect the equal-mouse mean.
- The model set was selected after inspecting earlier failures, so comparisons are exploratory.
- The ordinal readout is a descriptive projection of fixed simulations, not a refit or a mechanistic estimate of neural leak.
- BIC values use independent Monte Carlo rescores (30 repetitions, two seeds) and retain simulation noise.

## Open questions and next steps
- [ ] Add the eight candidates to an extended/supplementary Figure 5 table, without changing the main winner.
- [ ] Keep the temporal pulse mismatch explicit: neither the old nor new pulse-only winner captures the observed decline.
- [ ] Do not run a shared pulse-weight follow-up unless the paper needs an explicitly phenomenological amplitude-only sensitivity analysis.
