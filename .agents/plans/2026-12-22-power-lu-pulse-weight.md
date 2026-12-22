# Plan: Pulse weights in the winning power + leak + urgency model
Status: done
Created: 2026-12-22 by Codex
Related reports: reports/2026-12-22-power-pulse-weight-results.md; reports/2026-12-13-figure6-model-data-uncertainty.md; reports/2026-10-30-pulse-weight-joint.md

## Goal
Fit exactly matched reference, shared-pulse-weight, and pulse-time-weight extensions of the Figure 5 `power_leak_urgency` winner, compare held-out prediction, and test whether either extension reduces the Figure 6C pulse-choice bias gap. Deliver auditable fits, simulations, tables, plots, and a manuscript-ready summary in new versioned locations.

## Context
The existing motion-energy decomposition in `scripts/ddm/fit_mouse_ddm.py` represents each stimulus as the expected-pulse-removed input plus one or more expected filtered pulse channels. The simulator recombines these channels before the power-law front end. Existing parameters `noise_weight`, `noise_weight_2`, and `noise_weight_3` have bounds 0–20 and defaults of 1. The archived Figure 5 winner is `L1U1V1Z0G1` with `front_end=power`, `guess_model=fast_only`, responded-only QMLE, and five `cv0`–`cv4` folds over 25,493 joint trials.

The primary sampling unit is mouse (N=10). For each model and mouse, held-out score is `-sum(test_nll) / (sum(n_test) * ln(2))`; extension-minus-reference differences are positive when the extension predicts better. The primary uncertainty summary is a 95% BCa bootstrap interval over the 10 paired mouse differences, with a paired-t interval as a sensitivity check. Choice/RT and pulse/control score components are diagnostic decompositions of the same held-out likelihood, not separate primary claims.

## Assumptions
- `ddm/ddm_inputs_global_ucla_nofreeze.npz` and `ddm/fits_joint_power_integrators` are the exact Figure 5 inputs and saved winner fits; this will be asserted from IDs, counts, folds, settings, and fit metadata before fitting.
- The Figure 6C estimand is the mouse-equal mean over matched signed coherences of `P(right | right pulse) - P(right | left pulse)`, plus the separately reported 0% coherence cell, using observed schedule counts to collapse timing groups.
- Early/middle/late correspond to absolute scheduled pulse codes 1/2/3. A mouse exposes only the timing groups present in its input data.
- A fitted weight is flagged near a bound when it is within 1% of the 0–20 range (<=0.2 or >=19.8).

## Steps
- [x] 1. Audit the exact Figure 5 population, fold assignment, fit settings, motion-energy pulse decomposition, and Figure 6C trial/cell selection; save a machine-readable contract and hashes.
- [x] 2. Add focused tests proving: all unit weights recover the reference input within float32 precision and exactly recover simulated outcomes/likelihood under identical random draws; changing weights leaves no-pulse inputs identical; direction shares a weight within timing group; only available timing groups are parameterized.
- [x] 3. Add a Python-3.6-safe task builder and versioned task table for 180 isolated fits (3 families x 10 mice x five folds plus full data), using original bounds, likelihood, seeds where supported, and warm starts. Add completion audits and smoke commands for one mouse/full data and one held-out fold.
- [x] 4. Add deterministic held-out rescoring that reproduces or explicitly records the backend residual from stored total NLL and exports additive choice versus RT and pulse versus no-pulse components for matched simulation seeds.
- [x] 5. Add full-fit and out-of-fold simulations on the exact Figure 6C support, with matched seeds/repetitions, reference-versus-archive reproduction checks, timing-stratified pulse-choice contrasts, Monte Carlo stability checks, and no-pulse prediction checks.
- [x] 6. Add a single versioned aggregator that validates all fit/simulation files, reports per-mouse bits/trial and paired differences, summarizes weights and fold stability/bounds, quantifies pulse-bias gaps, and writes accessible SVG/PDF/PNG plots plus machine-readable tables/settings.
- [x] 7. Run local unit, real-input, smoke, and end-to-end fixture checks; inspect generated figures; document exact Hyak submission, monitoring, resubmission, simulation, sync, and aggregation commands without submitting jobs locally.
- [x] 8. After production outputs return, validate completion, run the final analysis, write the scientific report and manuscript-ready summary, update `.agents/STATUS.md`, and mark this plan done.

## Out of scope
- Changing the archived Figure 5/6 fits, browser JSON, manuscript figures, or raw inputs.
- Interpreting a pulse weight above 1 as identifying the biological source of amplification.
- Treating full-fit Figure 6 checks as held-out validation; out-of-fold checks will be reported separately.

## Log
- 2026-12-22: Existing shared and timing-specific motion-energy pulse-weight support was confirmed. The older 2026-10-30 comparison used a linear-input model, so it does not answer the requested extension of the power-law Figure 5 winner.
- 2026-12-22: Real-data audit found roundoff-level nonzero pulse channels on control trials in the old opt-in decomposition (max 1.19e-7). Updated `select()` to make controls exactly invariant to pulse weights. Unit-weight decomposed traces remain within one float32 epsilon of direct input and produced exactly identical matched-draw outcomes/NLL in the PSUIM10 smoke.
- 2026-12-22: Local `.venv` lacks pytest; no dependency was installed. All three focused test functions passed when invoked directly. Production fit smoke and final plot inspection remain pending Hyak.
- 2026-12-22: All 180 Hyak fits completed. The first 30-task simulation array failed before simulation because the local processed Figure 6C trial table was not mounted on Hyak. Froze the exact 23,229 selected trial IDs in a tracked manifest and removed that runtime dependency. Also removed the watcher’s invalid login-node Singularity smoke; each simulation bundle already audits all six fits and five held-out scores. A full 200-repetition PSUIM10 CPU bundle took 27.1 s, so the remaining simulations will run locally after syncing fits.
- 2026-12-22: The corrected 30-task Hyak array completed. All fits/bundles validated, final aggregation and figure inspection completed in `v005`, and the plan is done. Neither extension improves held-out prediction; small out-of-fold bias-gap reductions do not resolve the mismatch.
