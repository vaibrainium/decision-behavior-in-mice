# Comment 5: Pulse timing predictions from full-data fits

We simulated each mouse’s saved joint pulse and no-pulse fits from Figure 5. The two families were the winner `power_leak_urgency` (`L1U1V1Z0G1`) and the matched refitted zero-leak family `power_urgency` (`L0U1V1Z0G1`). Both used the power law, urgency, across-trial drift variability, and fast guesses. The fit audit verified the 25,493-trial, 10-mouse joint population and the shared parameter bounds. Each panel used 30 responses per input schedule per seed, for seeds 0 and 1. Eligibility was applied to each model’s own choices and response times.

## Figure 4D. Pulse onset stage

Neither model reproduced the stronger effect of early pulses. The observed early, middle, and late effects were 12.11, 6.70, and 1.30 percentage points of coherence. The leaky model predicted 1.30, 1.30, and 1.30, and the zero-leak model predicted 1.78, 2.00, and 2.23. The observed slope was −5.40 points per stage. The leaky slope was essentially flat (−0.043 and +0.044 by seed), while the zero-leak slope was slightly positive (+0.240 and +0.204). Leak moved the slope about 0.22 points per stage toward the observed value, and the zero-leak model was closer in overall stage amplitude (three-stage RMSE approximately 6.57 versus 6.97 points for the leaky model). Both effects left most of the early-to-late decline unexplained.

The ordinal fit used the archived 21,725 observed responses. The simulated readout retained 560,562 and 559,942 of 673,110 outcomes for the leaky model, and 565,020 and 565,458 for the zero-leak model. All ten optimizer starts converged for each fit, with no model readout parameters flagged near bounds. The winner’s seed-specific results reproduced the archived CPU simulation readouts.

[Onset overlay](figure4d_overlay.svg) · [Seed-specific onset estimates](figure4d_onset_estimates.csv) · [Counts by stage and mouse](figure4d_stage_counts.csv)

## Figure 4E. Pulse-to-response delay

Neither model reproduced the observed persistence. The observed dilution-adjusted effect stayed near its early level through 1.2 s and then weakened. The leaky model reversed sign in the 0.90–1.20 s bin and the zero-leak model reversed in the 1.20–1.50 s bin. In the final 2.10–5.00 s bin, mean model estimates were −18.41 and −14.13 percentage-coherence seconds, compared with −2.77 in the data. The zero-leak model was closer in both seeds. Normalized six-bin RMSE was 1.61 and 1.53 with leak versus 1.22 and 1.14 with zero leak. For the two seed-mean curves, RMSE was 1.57 and 1.18, respectively. Raw six-bin RMSE also favored zero leak in both seeds.

The archived zero-asymptote exponential gave an observed time constant of 1.112 s (archived mouse-bootstrap interval 0.45–3.73 s). It returned finite interior estimates of 0.241 and 0.241 s with leak and 0.267 and 0.284 s with zero leak. These are descriptions of the initial decline. The nonnegative exponential cannot reproduce either model’s late reversal. No primary-bin slope was nonpositive, and no exponential fit failed or hit a bound. The saved 0.10–0.30 s bin has a shallower psychometric slope and was excluded from the primary RMSE and exponential fit, as in the historical analysis.

The historical sham timings and 19,313 observed responses reproduced, including 17,900 responses in the six primary bins. The leaky model retained 503,242 and 503,141 of 587,370 simulated outcomes, with 462,700 and 462,481 in the primary bins. The zero-leak model retained 502,769 and 502,776 overall, with 460,070 and 460,029 in the primary bins. Each curve is normalized by its own mean dilution-adjusted effect across the three 0.30–1.20 s bins.

[Persistence overlay](figure4e_overlay.svg) · [All seven bins by seed](figure4e_persistence_estimates.csv) · [RMSE, response counts, and fits](figure4e_persistence_summary.csv)

## Interpretation and provenance

Allowing leak made the onset slope slightly closer to the observed decline, while the refitted zero-leak model more closely matched the overall onset curve and the persistence curve. Both models missed the strong early-onset advantage and the observed persistence. These are descriptive predictive checks from full-data fits on the same stimulus schedules used to select the observed readouts. Model markers average the two seeds. Model bars show their range. Observed bars use the archived 95% intervals.

Base code commit `58d55f2`. The [fit audit](fit_audit.csv) records all 20 full-data fit paths and hashes. The [settings](settings.json), [onset preparation](onset/preparation.json), and [persistence preparation](persistence/preparation_checks.json) record code and input provenance. Both current model simulations were newly generated with the CPU/Numba backend. The archived winner onset simulations also used CPU and reproduced to numerical precision. The archived persistence simulations used CUDA. No simulated archive outcomes were carried into this comparison. The persistence analysis retains the historical exclusion of late-onset strata. Model exponential fits use each simulation’s own mean delay within each bin.

```bash
CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=2 \
  .venv/bin/python -m scripts.paper.comment5_predictive_check \
  --output dissemination/comment5_predictive_check_2026-12-25/v002 --run
```

The entry point reuses `scripts.paper.pulse_model_primacy` for preparation, simulation, and the ordinal readout, and `scripts.ddm.pulse_dynamics_bridge` for preparation, simulation, and the dilution readout. Drop `--run` and point to an existing completed directory to regenerate only the final tables and plots.
