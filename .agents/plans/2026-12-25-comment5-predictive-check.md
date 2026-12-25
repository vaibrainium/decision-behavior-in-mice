# Plan: Comment 5 predictive check
Status: done
Created: 2026-12-25 by Codex
Related report: reports/2026-12-25-comment5-predictive-check.md

## Goal
Match the Figure 5 winner against its refitted zero-leak counterpart using the historical Figure 4D and 4E pulse readouts.

## Context
The onset-stage and persistence analyses use different historical trial selections. Reuse both repository estimators and the archived sham schedule.

## Assumptions
- Use all available stage data for the Figure 4D primary readout and the six 0.30–5.00 s bins for the Figure 4E primary comparison.
- Use the same available backend for both models. Report CPU and archived backend differences.

## Steps
- [x] Audit joint fits, inputs, provenance, and archived trial selection.
- [x] Reproduce both observed readouts and simulate both full-data fits with 30 repetitions per input at each of seeds 0 and 1.
- [x] Export seed-specific estimates, counts, overlays, and exponential-fit diagnostics.
- [x] Verify outputs against archives and write the Comment 5 and agent reports.

## Out of scope
Refitting models with verified existing joint fits or changing manuscript outputs.

## Log
- 2026-12-25: Located the ten saved zero-leak full-data fits and the archived onset and persistence commands.
- 2026-12-25: Audited all 20 matched joint full-data fits on 25,493 responded trials. The archived onset cells and persistence curves reproduced. Persistence metadata reproduced exactly, including sham assignments, and the observed exponential estimate reproduced at 1.112 s. Fresh CPU simulations for both models are in progress.
- 2026-12-25: Both seeds completed for both panels. The winner onset predictions matched the archived CPU readout. The persistence comparison used fresh CPU outputs for both models, whereas the persistence archive used CUDA. Both results, counts and fit diagnostics are in `dissemination/comment5_predictive_check_2026-12-25/v001`.
