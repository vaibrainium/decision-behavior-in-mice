# Plan: Comment 7 trial-level response-time floor
Status: done
Created: 2026-12-25 by Codex
Related report: reports/2026-12-25-comment7-rt-floor.md

## Goal
Compare the exact-floor and immediately-above-floor response fractions from observed Figure 5 trials and the archived full-data winner.

## Steps
- [x] Verify saved trial identities, pulse status, and observed RT threshold counts.
- [x] Run 30 fixed-fit simulations per trial per seed (0 and 1), retaining native pre- and post-mapping RTs.
- [x] Audit simulated draws, export pooled and stratified results, and plot the exact-floor mass separately.
- [x] Update the reviewer reply and record the reproducible provenance.

## Out of scope
Refitting parameters or testing how the floor affects fitted urgency.

## Log
- 2026-12-25: Observed audit reproduced all four thresholds and both pulse-status totals. Existing archives did not retain the full exact set of outcomes with native pre-mapping RTs. Started fresh simulations on CPU with the original RT mapper and per-mouse seeds derived from master seeds 0 and 1.
