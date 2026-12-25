# Plan: Comment 6 full-coherence checks
Status: active
Created: 2026-12-25 by Codex

## Goal
Quantify fitted fast-guess attribution at full coherence and audit/refit the archived Figure 5 cross-validation comparison with full-coherence trials excluded.

## Steps
- [x] Audit Comment 2 production bundles and task targets. Save direction-level and equal-mouse estimates.
- [x] Freeze the original 42 families, 10 mice, five folds, and programmed baseline filter. Audit original fit options and reproduce archived scores.
- [x] Implement and smoke-test a checkpointed Hyak grid for 2,100 reduced refits and fixed-fit rescoring.
- [ ] Run the grid through completion where access permits. Validate and summarize all reduced scores, then update the reply.

## Out of scope
Overwriting archived results or treating latent component labels as observed guesses.

## Log
- 2026-12-25: Located ten production simulation bundles and the frozen Figure 5 score table. No reply.md was found in the shared workspace.
- 2026-12-25: Audited the production simulation bundles through a scoped NumPy compatibility reader and reproduced the observed error counts from task targets. Saved the 2,100-task grid and completed a one-generation reduced fold smoke test. Hyak SSH requires interactive authentication, so production submission remains with the author.
- 2026-12-25: Completed all 500 fixed-fit rescores for the five leading families on full and reduced held-out folds. Four local smoke fits passed across the main model, nominal extrema, pulse weights, and normalized urgency gating. Reply documents the scoring-only result and pending refit comparison.
