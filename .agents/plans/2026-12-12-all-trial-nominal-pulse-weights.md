# Plan: All-trial nominal-coherence pulse weights
Status: done
Created: 2026-12-12 by Codex
Related reports: reports/2026-12-12-all-trial-nominal-pulse-weight-setup.md

## Goal
Implement and validate two all-trial extensions of normalized nominal coherence + ordinary leak/urgency without drift variability: one shared pulse weight and one early/middle/late pulse-weight model. Produce reproducible Hyak task commands without submitting jobs.

## Context
The fixed-weight all-trial `nominal_norm_leak_urgency_no_sv` candidate is the best new nominal nonlinear candidate but does not replace the existing motion-energy winner and captures only about 20% of the observed pulse-timing slope. Existing pulse-weight machinery is restricted to motion-energy inputs and must not be reused silently for nominal coherence.

## Assumptions
- Fit control and pulse trials jointly using `cv0`–`cv4` and `all` splits.
- Use variant `L1U1V0Z0G1`, fast-only guesses, normalized nominal coherence, ordinary leak/urgency bounds, and responded-only data.
- Define a weighted nominal pulse as baseline coherence plus a fitted weight times the pulse replacement minus baseline; apply the nonlinear front end after channel recombination.
- Fit only the shared-weight and onset-specific-weight extensions. Do not add power, `s_v`, UGM, or pulse-only variants.
- Do not alter the frozen Figure 5 candidate table or submit cluster jobs.

## Steps
- [x] 1. Audit the existing motion-energy pulse-channel construction, task-table conventions, and warm-start behavior.
- [x] 2. Implement nominal shared and onset-specific pulse channels with exact weight-one nesting.
- [x] 3. Add focused tests for reconstruction, parameter construction, channel assignment, and invalid combinations.
- [x] 4. Add two opt-in all-trial task families and generate a versioned task table.
- [x] 5. Verify task counts, unique output paths, model construction, syntax, and a local smoke evaluation.
- [x] 6. Document the Hyak autosubmit, monitoring, sync, and post-fit scoring sequence without running external jobs.

## Out of scope
Pulse-only fits, power-transformed nominal coherence, drift variability, UGM bounds, time-varying likelihood weights, figure changes, and scientific claims before returned fits are scored.

## Log
- 2026-12-12: Author approved focusing on all-trial fits only.
- 2026-12-12: Implementation, seven focused tests, real-data exact-nesting smoke test, and 120-task table complete at commit `10c6cb2`. No jobs submitted. See `reports/2026-12-12-all-trial-nominal-pulse-weight-setup.md`.
