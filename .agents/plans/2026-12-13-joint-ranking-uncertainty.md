# Plan: Joint-model ranking uncertainty
Status: done
Created: 2026-12-13 by Codex
Related reports: `../reports/2026-12-13-joint-ranking-uncertainty.md`

## Goal
Replace the manuscript placeholder about the all-trial joint-model ranking with a paired mouse-level confidence interval and a repeated-simulation-seed rescore of the leading `power_leak_urgency` model versus `power_ugm`.

## Context
Figure 5 ranks `power_leak_urgency` first and `power_ugm` second by equal-mouse held-out bits/trial, but the current table reports point estimates only. Existing multiseed work applies to pulse-only fits and cannot establish stability of this joint comparison.

## Assumptions
- Primary estimand: equal-mouse mean of within-mouse held-out bits/trial difference, `power_leak_urgency - power_ugm`; positive favors the leading model.
- Sampling unit is mouse (N=10). Folds and simulator seeds are repeated measurements, not independent biological units.
- Primary interval: paired 95% BCa bootstrap over mice with a fixed RNG seed; percentile and paired-t intervals are sensitivity summaries.
- Repeated scoring holds every CV-fit parameter fixed and reruns the original response-conditioned QMLE at five independent simulator seeds, 15 repetitions per input, using the original fold assignments.
- This is a focused two-model uncertainty audit, not a new model-selection search.

## Steps
- [x] 1. Verify family identities, fold paths, input mappings, and the original held-out likelihood definition.
- [x] 2. Implement a versioned two-family joint multiseed rescore with exact stored-score reproduction checks.
- [x] 3. Run five seeds locally and verify complete mouse × fold × family × seed coverage.
- [x] 4. Compute paired mouse-level effect estimates and confidence intervals, plus seed-wise ranking stability.
- [x] 5. Draft replacement manuscript language with precise scope and caveats.
- [x] 6. Write a reproducible report and update repository status.

## Out of scope
Refitting model parameters, comparing additional families, changing Figure 5 artwork, or treating folds/seeds as independent samples.

## Log
- 2026-12-13: Placeholder mapped to `power_leak_urgency` versus restricted `power_ugm`; existing pulse-only multiseed audit is not applicable.
- 2026-12-13: Completed 500 fixed-parameter score evaluations. The leader won 4/5 seeds, but both stored-score and five-seed paired mouse-level BCa intervals included zero. Analysis commit `1981e49`; report `../reports/2026-12-13-joint-ranking-uncertainty.md`.
