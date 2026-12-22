# Plan: No-pulse leak comparison and Figure 5 time constants
Status: done
Created: 2026-12-21 by Codex
Related reports: `../reports/2026-12-21-no-pulse-leak-setup.md`; `../reports/2026-12-22-no-pulse-leak-results.md`

## Goal
Run a matched, fivefold no-pulse comparison of the Figure 3 ACC-ME accumulator with leak fixed at zero versus leak free on 0–5 s^-1, fit both models to full data, and relate the saved Figure 5 winner's fitted leak time constants descriptively to Figure 4E without altering manuscript fits.

## Context
Figure 3 used 14,014 no-pulse trials from 10 mice and existing fivefold fits/scores. Figure 5's selected joint family is `power_leak_urgency`, loaded from `ddm/fits_joint_power_integrators/<mouse>_L1U1V1Z0G1_all.pkl`. Figure 4E reports a descriptive response-delay time constant of 1.11 s (95% bootstrap interval 0.45–3.73 s), and archived model readouts are expected at `dissemination/pulse_dynamics_2026-11-13/all_readouts.csv`.

## Assumptions
- The biological sampling unit for the paired score contrast is mouse (N=10); folds and trials are not independent replicates for the interval.
- Primary score is each mouse's summed held-out log likelihood divided by its held-out trial count and ln(2), with the paired contrast defined as free leak minus zero leak; positive values favor free leak.
- The original Figure 3 input archive and split labels are authoritative only after exact trial-ID/count verification against the published analysis artifacts.
- A fixed zero-leak implementation must be structurally identical to the free-leak ACC-ME model except for lambda, including input, urgency, drift variability, guess model, response filtering, parameter bounds, optimizer, likelihood, repetitions, and scoring.
- Figure 4E and fitted model tau values are compared descriptively only because their estimands differ and their trial data overlap.

## Steps
- [x] 1. Trace Figure 3 ACC-ME inputs, exact 14,014 trial IDs, fivefold assignments, fit variant, likelihood, optimizer, seeds, repetition count, and parameter bounds; save a machine-readable provenance audit.
- [x] 2. Trace and extract the saved Figure 5 `power_leak_urgency` full-data lambda values, compute tau = 1/lambda, flag exact/near bounds, and audit the archived Figure 4E readouts for no-leak and winning leaky models.
- [x] 3. Implement a versioned, non-overwriting matched zero-versus-free leak workflow that reuses the original folds and scoring and records all settings/seeds.
- [x] 4. Smoke-test both models on one mouse; verify fit completion, parameter constraints, and identical held-out trial IDs/counts before scaling.
- [x] 5. Run all 10 mice across five folds and full data using the repository's permitted compute workflow; monitor through completion and audit output coverage.
- [x] 6. Calculate per-mouse bits/trial, paired free-minus-zero differences, equal-mouse mean, 95% mouse-level interval, number favoring free leak, full-fit lambda bound diagnostics, and objective-profile/identifiability evidence near lambda = 0 where supported.
- [x] 7. Write machine-readable results/settings, a manuscript-ready summary separating support from uncertainty, a reproducible report, and update `.agents/STATUS.md`.

## Out of scope
Changing existing manuscript fit files or figures, selecting among additional model families, interpreting Figure 4E tau as the model leak constant, or submitting cluster jobs without an explicit author-run command as required by repository policy.

## Log
- 2026-12-21: New task; no overlapping active plan was found. Statistical estimand and mouse-level uncertainty were prespecified before inspecting outcome differences.
- 2026-12-21: Initial provenance run stopped because 792 of the 14,014 model controls have raw `is_pulse_trial=True`; all are `pulse_type=0` schedules whose replacement coherence equals baseline. The authoritative Figure 3/control-fold definition is `sched_pulse_type=0`, so the audit was revised to retain and explicitly document these physically unchanged trials.
- 2026-12-21: The second provenance run exposed a NumPy audit-only type error (`equal_nan=True` on string arrays). The comparison now uses NaN-aware equality only for floating/complex arrays; no scientific inputs or fit settings changed.
- 2026-12-21: Steps 1-4 complete. A reduced local CPU smoke test (PSUIM10 ccv0, one repetition and one optimizer generation) passed for both variants on the same 55 held-out trial IDs. The production grid is 100 CV jobs (15 repetitions) plus 20 full-control jobs (50 repetitions). This container has no CUDA device and no `sbatch`/`squeue`; repository policy requires the author to launch the prepared Hyak autosubmit command. No production fits were submitted.
- 2026-12-21: Analysis implementation, task table, and provenance bundle committed as `d853d9c`; production launch remains the next step.
- 2026-12-22: Author completed and synchronized all 120 production fits. Two timed-out fits resumed from checkpoints; final audit found 120 successful PKLs, zero checkpoints, zero empty files, and no iteration-cap contacts.
- 2026-12-22: Prespecified paired BCa result favors free leak by 0.00520 bits/trial [0.00128, 0.01155], 7/10 mice. Interpretation remains modest because the paired-*t* interval crosses zero and four full-data λ estimates are effectively zero.
