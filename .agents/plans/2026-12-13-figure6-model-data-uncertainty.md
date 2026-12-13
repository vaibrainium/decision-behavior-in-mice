# Plan: Figure 6 model-data discrepancy uncertainty
Status: done
Created: 2026-12-13 by Codex
Related reports: `../reports/2026-12-13-figure6-model-data-uncertainty.md`

## Goal
Replace the Figure 6 uncertainty placeholder with mouse-level confidence intervals for the observed-minus-predicted pulse-choice contrast and pulse response-time discrepancy, using the exact selected Figure 6 support and saved full-fit predictions.

## Context
The selected Figure 6 uses the all-trial `power_leak_urgency` model and collapses early/middle/late pulse schedules within mouse using observed schedule counts before equal-mouse aggregation. Current panels show observed SEM but no interval for model-data discrepancies.

## Assumptions
- Primary choice estimand: within mouse, the observed minus predicted directional pulse effect, where the effect is `P(right | rightward pulse) - P(right | leftward pulse)` at matched signed baseline coherences, averaged equally across available matched coherences.
- Primary RT estimand: within mouse, observed minus predicted mean RT across the displayed pulse direction x coherence cells, averaged equally across cells after the notebook's timing collapse.
- Positive choice discrepancy means the observed directional pulse effect is larger than predicted. Positive RT discrepancy means observed responses are slower than predicted.
- Mouse is the sampling unit (N = 10). Timing cells, coherence cells, trials, and saved simulation repetitions are repeated measurements, not biological replicates.
- Primary uncertainty is a 95% BCa bootstrap across mouse-level discrepancies with a fixed seed; percentile and paired-t intervals are sensitivity summaries.
- This audits descriptive full-fit predictions and does not convert Figure 6 into held-out validation.

## Steps
- [x] 1. Reproduce the selected Figure 6 timing-collapse and verify exact observed/predicted support.
- [x] 2. Implement versioned mouse-level pulse-choice and RT discrepancy summaries with coherence-resolved audit tables.
- [x] 3. Compute paired estimates, confidence intervals, diagnostics, and sensitivity summaries.
- [x] 4. Verify results independently against the saved Figure 6 source and run completeness tests.
- [x] 5. Draft precise replacement Results/caption language.
- [x] 6. Write a reproducible report, update status, and commit only scoped files.

## Out of scope
Refitting or resimulating decision models, changing Figure 6 artwork, treating model simulation repetitions as independent, or testing control-trial discrepancies unless needed as a clearly labeled sensitivity analysis.

## Log
- 2026-12-13: Selected scope mapped to the current two-column all-trial Figure 6 (`power_leak_urgency`), not the pulse-only Figure 6B alternative.
- 2026-12-13: The prior Figure 7 audit was found to define pulse separation at zero baseline coherence. Retained the predeclared Figure 6-wide equal-coherence mean as primary and added the established zero-coherence contrast as a complementary estimate; did not replace the primary after viewing its result.
- 2026-12-13: Added control-panel RT discrepancy as a labeled secondary analysis because the placeholder's plural “response-time differences” could refer to both Figure 6 RT panels. Pulse RT remains primary.
- 2026-12-13: Completed v3. The model underpredicts the curve-wide directional choice effect by 6.30 percentage points (95% BCa CI 2.06 to 10.47), while pulse and control RT intervals include zero. Analysis commit `1c2b452`; report `../reports/2026-12-13-figure6-model-data-uncertainty.md`.
