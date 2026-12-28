# Plan: Fast-error analysis for reviewer comment 2
Status: done
Created: 2026-12-22 by Codex
Related reports: [Comment 2 production results](../reports/2026-12-28-fast-error-results.md)

## Goal
Quantify the observed correct-versus-error RT pattern, diagnose the fitted Figure 5 model's evidence and fast-guess branches, and test by matched fivefold refits whether free starting-point variability improves held-out prediction. Preserve trial-level provenance and publish machine-readable results and figures in a new versioned output.

## Context
The exact Figure 3 control population is the 14,014 responded no-pulse trials in `ddm/ddm_inputs_global.npz`, already independently audited in the no-pulse leak analysis. The winning Figure 5 family loads `ddm/fits_joint_power_integrators/<mouse>_L1U1V1Z0G1_all.pkl`; its original joint fits use `ddm/ddm_inputs_global_ucla_nofreeze.npz`, responded-only preprocessing, the power front end, fast-only guesses, 15 simulation repetitions, folds `cv0`-`cv4`, and the `all` split. There are 10 saved Z0 full-data fits and no saved Z1 fits in that folder.

## Assumptions
- The independent unit for group summaries and inference is the mouse (N=10), with the two signed-coherence directions averaged within mouse.
- The primary statistic is mean error RT minus mean correct RT; negative values indicate faster errors.
- Exact two-sided sign-flip tests enumerate all mouse-level sign assignments using the absolute equal-mouse mean as the statistic. Holm correction applies only to 9%, 18%, and 36%; 100% is reported separately without joining that family.
- The sensitivity analysis retains a mouse/coherence only when each signed direction contains at least 10 correct and 10 error responses.
- Simulation repetitions will be chosen by a documented Monte Carlo stability check, use fixed seeds, and preserve the fitted model's 0.30 s floor and 5 s response window.
- Production starting-point fits are 120 independent jobs: 10 mice x 2 variants x (`cv0`-`cv4` plus `all`). They will be written to `ddm/fits_fast_error_sz_2026-12-22_v1`, separate from manuscript fits.

## Steps
- [x] 1. Freeze and audit the exact observed trial population, IDs, response window, correctness definition, per-cell counts, primary summaries, sensitivity summaries, and exact sign-flip/Holm inference.
- [x] 2. Audit and test the simulator's fast-guess branch labels and Z sampling; add a backwards-compatible way to retain explicit evidence/guess/lapse component labels in forward simulations.
- [x] 3. Implement a versioned fast-error analysis pipeline that loads the original Figure 5 fits, verifies fit settings and trial overlap, simulates matched control inputs with fixed seeds, runs evidence-only and guessing-off diagnostics, and writes trial-level and aggregate outputs.
- [x] 4. Implement the matched Z0-versus-Z1 fit task table and completion/scoring audit using the original joint inputs, folds, likelihood, bounds, front end, guesses, and common held-out scoring seed.
- [x] 5. Verify locally: unit tests, observed analysis, one-mouse simulation smoke test, task-table dry run, and a deliberately short one-mouse fit smoke test in a temporary output.
- [x] 6. Run and validate all production fits through the repository's Hyak workflow, then sync only the new fit folder. If this environment cannot submit to Hyak, provide the exact submit/status/sync commands and record the external-run checkpoint without claiming completion.
- [x] 7. Generate machine-readable per-mouse results, fit/settings audits, parameter-bound flags, correct/error RT distribution plots (including the 0.30 s floor), Monte Carlo diagnostics, and a Results-ready summary in `dissemination/fast_error_2026-12-22/v003`.
- [x] 8. Verify exported SVG/PDF/PNG files visually and mechanically, write the scientific report with exact reproduction commands and commit provenance, update `.agents/STATUS.md`, and mark this plan done.

## Out of scope
No manuscript figure or existing fit/result file will be overwritten. The guessing-off simulation is a fixed-parameter diagnostic, not a refit or evidence for a better generative model. Agreement between distributions and held-out score improvement will be reported as separate outcomes.

## Log
- 2026-12-22: Initial audit confirmed `sz ~ Uniform(z-sz/2, z+sz/2)` followed by clipping to [0.01, 0.99], and the fast-guess component is selected by `u0 < p_guess` before response-window mapping. The current public forward-simulation output does not retain that component label.
- 2026-12-22: The first PSUIM10 simulation smoke test stopped at an audit assertion that incorrectly expected each mouse's fit to have all 25,493 joint trials. Figure 5 fits are per mouse (`n_train=425` for PSUIM10); 25,493 is the sum across mice. The assertion was corrected to the exact responded joint count for that mouse before any simulation output was written.
- 2026-12-22: Observed analysis completed in `dissemination/fast_error_2026-12-22/v001`. Component annotation and both local smoke tests pass. Production simulation and fitting remain at the Hyak submission checkpoint documented in `RUN_ON_HYAK.md`.
- 2026-12-22: The first ten-mouse aggregation smoke test exposed an unused pre-scenario calculation that mixed fitted and guess-off rows and produced duplicate cell indices. It was removed; scenario-specific calculation was already the intended path. No production outputs were affected.
- 2026-12-22: The corrected aggregation smoke test then showed that a group guess-fraction table counted the two coherence directions as 20 rows while labeling the count `n_mice`. The final implementation now averages directions within each mouse first and reports N=10; the direction-specific table is retained separately.
- 2026-12-22: Hyak login-node `python3` could not unpickle newer-NumPy fit metadata (`ModuleNotFoundError: numpy._core`). `make_fast_error_sz_tasks --check` now validates the already tracked 120-row task table structurally without opening fit pickles; actual table generation retains the deep reference-fit audit inside the modern analysis environment.
- 2026-12-27: Collected ten production winner bundles and all 100 CV fits in v002. The matched CV estimate is −0.001391 bits/trial (95% BCa −0.003534 to +0.000868), with 5/10 mice improving. Eighteen of 20 full-data fits are local. Missing full-data tasks are 109 (PSUIM7 Z0) and 115 (DBM6 Z1); check or resume those on Hyak using the original task table before collecting the matched refit simulations. Noninteractive SSH was denied and local CUDA is unavailable. The reviewer reply remains pending.
- 2026-12-28: All 120 production fits and all 30 simulation bundles transferred and passed audits. Saved final results in v003 and inserted the Comment 2 reply. v002 was the local interim collection with two full-data fits outstanding.
