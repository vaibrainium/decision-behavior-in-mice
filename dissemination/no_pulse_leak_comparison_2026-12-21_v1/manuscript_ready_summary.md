# Matched no-pulse leak comparison and fitted time constants

## Result supported by the no-pulse trials

On the exact 14,014 responded control trials used in Figure 3, allowing the ACC-ME accumulator's leak rate to vary from 0 to 5 s⁻¹ improved the equal-mouse held-out log score by 0.00520 bits/trial relative to fixing leak at zero (10 mice; mouse-level SD 0.00837; prespecified paired BCa 95% bootstrap interval 0.00128 to 0.01155). Seven of ten mice favored free leak. All 120 fits succeeded, none reached the optimizer iteration cap, and each model scored the same held-out trials.

The advantage was small and heterogeneous. A conventional paired-*t* sensitivity analysis gave *t*(9) = 1.96, two-sided *p* = 0.081, with a 95% interval of -0.00079 to 0.01118 bits/trial; the paired differences did not show a clear normality departure (Shapiro–Wilk *W* = 0.916, *p* = 0.322), but 10 mice provide limited diagnostic power. Thus the prespecified mouse-bootstrap result supports a modest average predictive benefit of free leak, not a large or uniform separation of mechanisms.

## Information near zero leak

Four of ten full-data free-leak estimates were at or effectively at the lower bound (λ ≤ 0.05 s⁻¹), and the corresponding nested training-objective improvements were no larger than the optimizer's 1-NLL stopping tolerance. Across cross-validation fits, 11 of 50 free-leak estimates were near zero; none was near the 5 s⁻¹ upper bound. The no-pulse objective therefore provides little local information about leak for several mice. The data distinguish free from zero leak modestly at the equal-mouse cohort level, but do not consistently identify a finite slower-leak timescale in every animal.

| Mouse | Zero-leak held-out bits/trial | Free-leak held-out bits/trial | Free minus zero |
|---|---:|---:|---:|
| DBM12 | -2.96981 | -2.97038 | -0.00057 |
| DBM13 | -1.48523 | -1.46143 | +0.02380 |
| DBM14 | -1.71696 | -1.70466 | +0.01230 |
| DBM15 | -2.03932 | -2.03537 | +0.00394 |
| DBM5 | -3.95882 | -3.95807 | +0.00075 |
| DBM6 | -4.00166 | -3.99846 | +0.00320 |
| PSUIM10 | -0.89438 | -0.89954 | -0.00516 |
| PSUIM5 | -3.75052 | -3.74508 | +0.00544 |
| PSUIM6 | -4.02791 | -4.01805 | +0.00985 |
| PSUIM7 | -4.15381 | -4.15539 | -0.00158 |

Full-data free-leak estimates were: DBM12, 0.000003 s⁻¹ (τ ≈ 3.25×10⁵ s; near lower bound); DBM13, 0.000006 s⁻¹ (τ ≈ 1.57×10⁵ s; near lower bound); DBM14, 0.240 s⁻¹ (τ = 4.17 s); DBM15, 0.138 s⁻¹ (τ = 7.26 s); DBM5, 1.789 s⁻¹ (τ = 0.559 s); DBM6, 0.248 s⁻¹ (τ = 4.03 s); PSUIM10, 0 s⁻¹ (τ = ∞; lower bound); PSUIM5, 0.00000065 s⁻¹ (τ ≈ 1.54×10⁶ s; near lower bound); PSUIM6, 0.842 s⁻¹ (τ = 1.19 s); and PSUIM7, 0.244 s⁻¹ (τ = 4.10 s). No estimate was near the upper bound.

## Figure 5 model versus Figure 4E

For the saved Figure 5 `power_leak_urgency` winner, fitted λ values ranged from 0.130 to 1.484 s⁻¹ (median 1.168), corresponding to τ values from 0.674 to 7.711 s (median 0.864; interquartile range 0.761–1.358). None was zero or within 1% of either fitting bound. Nine of ten model τ values fell within Figure 4E's descriptive 0.45–3.73 s bootstrap interval around 1.11 s; DBM15's τ was 7.711 s.

This numerical overlap does not equate the estimates. Figure 4E measures how a pulse's influence on choice changes with response delay, whereas model λ controls decay of accumulated evidence, and the analyses use overlapping trial data. Moreover, archived fixed-fit readouts show that neither model reproduces the observed Figure 4E time course: the normalized post-0.3-s RMSE was 1.087 for the no-leak joint model and 1.574 for the Figure 5 leaky winner, with both declining earlier and becoming more negative than the data. These readouts are descriptive and are not an independent validation set.

## Reproducibility

Fit settings and input hashes are in `manifest.json`; per-fit paths, hashes, convergence flags, trial counts, and timings are in `fit_inventory.csv`; the final analysis definition and interval are in `results_manifest.json`. Fits are stored separately from manuscript fits at `/mnt/data/processed/ddm/fits_no_pulse_leak_2026-12-21_v1/`.
