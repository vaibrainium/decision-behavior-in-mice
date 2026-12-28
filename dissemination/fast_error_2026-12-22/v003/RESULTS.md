# Comment 2 — Faster errors, fast guesses, and starting-point variability

**The Figure 5 winner captures the direction of faster errors on average and underestimates their magnitude.** We used the exact 14,014 no-pulse trials, the task-assigned correct side, and the original 0.30–5.00 s response window. We averaged signed directions within mouse and weighted mice equally. Predictions use 200 repetitions per trial from the archived full-data `power_leak_urgency` fits.

| Absolute coherence | Observed error − correct RT (ms) | Predicted (ms) | Predicted − observed (ms) | Mice with faster errors, observed / predicted |
|---|---:|---:|---:|---:|
| 9% | −126 | −6 | +121 | 8/10 · 5/10 |
| 18% | −106 | −12 | +94 | 8/10 · 7/10 |
| 36% | −154 | −42 | +112 | 8/10 · 7/10 |
| 100% (separate) | −468 | −254 | +214 | 9/10 · 9/10 |

The observed paired sign-flip tests at 9%, 18%, and 36% yielded Holm-adjusted p values of 0.264, 0.264, and 0.432. Requiring at least 10 correct and 10 error responses in each observed direction retained 9, 9, and 7 mice. On those same mice, observed versus predicted differences were −83 versus −13 ms, −82 versus −26 ms, and −325 versus −51 ms. In that sensitivity analysis, only 36% met the Holm-adjusted 0.05 threshold (p = 0.047). At 100%, the separate observed p value was 0.0039. The minimum-count check retained eight mice at this coherence (−354 ms observed, −255 ms predicted). [Timing comparisons](paired_rt_comparison_group.csv) · [Observed inference](observed_inference.csv) · [RT distributions](rt_distributions_winner.svg)

**Fast guesses produce the faster-error pattern in the fitted winner.** With guessing disabled and the other parameters and evidence draws held fixed, the mean error-minus-correct differences became +101, +182, +333, and +676 ms at 9%, 18%, 36%, and 100%. These were shifts of +106, +194, +375, and +930 ms from the fitted predictions. Every mouse had slower errors at each coherence when guessing was disabled. The model assigned 26.5%, 29.5%, 35.7%, and 59.6% of simulated errors to guesses, versus 21.2%, 19.8%, 17.5%, and 13.2% of correct responses, averaging signed directions within mouse. Comment 6’s count-based 59.4% pools directions within mouse. Across all no-pulse inputs, 2,437,482 of 2,802,800 draws produced eligible responses with guesses (13.03% nonresponse), versus 2,359,968 of 2,802,800 without guesses (15.80% nonresponse). [Guess-off timing](model_group.csv) · [Guess fractions](guess_branch_fraction_group.csv) · [Response counts](simulation_response_counts_group.csv)

**Free starting-point variability gave no mean held-out gain.** On the original 25,493 joint trials and five folds, Z1 minus Z0 was −0.00139 bits/trial (paired 95% BCa interval −0.00353 to +0.00087), with five of ten mice favoring Z1. All 120 fits passed the audit and finished below the iteration cap. In the matched full-data simulations, freeing `sz` shifted error-minus-correct RT by +9, +15, +2, and +47 ms at 9%, 18%, 36%, and 100%, respectively, moving the means farther from the observed differences. All full-data Z1 `sz` estimates were near zero (0–0.00145 on a 0–0.9 scale). Equal-mouse fitted `p_guess` went from 18.64% to 19.15%, falling in three mice. The simulated share of errors assigned to guesses increased at each coherence. [Held-out scores](sz_heldout_comparison.csv) · [Fit audit](sz_fit_audit.csv) · [Paired refit RTs](sz_paired_rt_differences_by_mouse.csv) · [Paired parameters](sz_paired_full_parameters.csv)

## Audit and reproduction

All three sets used the exact 14,014 no-pulse trial IDs and 200 repetitions per trial in both fitted and guess-off scenarios. Each bundle's fit and stimulus input hashes, repetition and trial-ID pairs, response window, and seed were verified. The task target agreed with signed coherence on nonzero trials. Matched evidence responses had identical choices and response eligibility. The only RT representation differences were at the 0.300 s floor and within 20 ns. The audit settings record the count for each bundle. The distributions pool signed directions within mouse for the CDFs. The error-minus-correct means average signed directions within mouse.

The CV audit reconstructs train and held-out IDs from the original joint input and fold code and checks counts, settings, and finite scores against the saved fits. Group CV scoring uses an equal-mouse mean, with scores pooled over held-out trials within each mouse. The 95% BCa interval uses 20,000 paired mouse bootstrap samples. All Z1 values of `sz` were within 1% of the lower bound in the full-data fits, and two were exactly zero.

[Simulation provenance](simulation_summary_settings.json) · [CV settings and interval](sz_fit_summary.json) · [Refit Z0 RT distributions](rt_distributions_refit_Z0.svg) · [Refit Z1 RT distributions](rt_distributions_refit_Z1.svg)

To reproduce, run from the repository root, using a fresh versioned directory as `OUT`. Commands use the original archived winner bundles and the matched refits collected on Hyak.

```bash
DDM=/mnt/data/processed/ddm
mkdir -p "$OUT"
cp dissemination/fast_error_2026-12-22/v001/observed_*.csv "$OUT/"
cp dissemination/fast_error_2026-12-22/v001/observed_settings.json "$OUT/"
.venv/bin/python -m scripts.ddm.fast_error_analysis summarize-fits --fits "$DDM/fits_fast_error_sz_2026-12-22_v1" --output "$OUT"
.venv/bin/python -m scripts.ddm.fast_error_analysis summarize-simulations \
  --simulation "winner=$DDM/fast_error_sim_2026-12-22_v1" \
  --simulation "refit_Z0=$DDM/fast_error_sim_sz0_2026-12-22_v1" \
  --simulation "refit_Z1=$DDM/fast_error_sim_sz1_2026-12-22_v1" --output "$OUT"
```

The paired RT table pivots the fitted, all-response rows for refit Z0 and Z1 in `model_per_mouse.csv` by mouse and absolute coherence, converts seconds to milliseconds, and subtracts Z0 from Z1. The paired full-data parameter table pivots the `sz` and `p_guess` rows in `sz_full_parameters.csv` by mouse and variant and subtracts the fitted Z0 `p_guess` from the fitted Z1 value.
