# Report: pulse-evidence weights in the Figure 5 winner
Date: 2026-12-22   Agent: Codex   Commit: pending
Plan: plans/2026-12-22-power-lu-pulse-weight.md

## Question
Does a shared or early/middle/late weight on expected pulse evidence improve held-out prediction by the winning `power_leak_urgency` model and reproduce the Figure 6C pulse-choice bias?

## Summary
No extension improved overall held-out prediction. The shared model was effectively tied with the matched reference, while timing-specific weights were slightly worse and favored in only 1/10 mice. Both extensions reduced the out-of-fold pulse-choice gap by approximately 0.6–0.7 percentage points, but left a roughly 5.9-point underprediction, had paired-t sensitivity intervals crossing zero, and did not improve the joint choice/RT score. Full-data weights clustered near one and were unstable across folds, providing no robust evidence for pulse amplification.

## Findings
- VERIFIED: all 180 fits succeeded (three families x 10 mice x five folds plus full data), and all 30 simulation bundles passed exact GPU score reproduction. Stored-minus-recomputed NLL residuals are at floating precision. Sources: `/mnt/data/processed/ddm/fits_power_lu_pulse_weight_*_2026-12-22_v1`, `/mnt/data/processed/ddm/power_lu_pulse_weight_sim_2026-12-22_v1`, and `v005/fit_audit.csv`, `v005/heldout_score_reproduction.csv`; command `.venv/bin/python -m scripts.ddm.power_lu_pulse_weight analyze --sim-dir /mnt/data/processed/ddm/power_lu_pulse_weight_sim_2026-12-22_v1 --output dissemination/power_lu_pulse_weight_2026-12-22/v005`.
- VERIFIED: shared-minus-reference held-out score was −0.000032 bits/trial (mouse-level 95% BCa −0.001068 to 0.001029), with 5/10 mice positive. Timing-minus-reference was −0.000767 (−0.001566 to 0.000360), with 1/10 positive. Source: `v005/heldout_scores_per_mouse.csv` and `v005/heldout_score_summary.csv`.
- VERIFIED: exact additive contributions to all-trial held-out score were, for shared: no-pulse choice −0.000090, no-pulse RT −0.000159, pulse choice +0.000067, pulse RT +0.000149 bits/trial; for timing: −0.000314, −0.000337, −0.000308, and +0.000192, respectively. Positive favors the extension. Source: `v005/heldout_score_components_summary.csv` (`contribution_bits_per_all_trial`).
- VERIFIED: full-data weights had no bound contacts. Shared median/range was 1.000/0.857–1.079. Timing early was 1.022/1.000–1.397, middle 1.000/0.451–1.048, and late 1.006/0.951–1.038 (late N=6). Fold estimates were unstable: timing middle reached the prespecified lower-bound zone in DBM12 cv0 (0.182) and PSUIM6 cv4 (0.149); shared PSUIM10 cv0 reached 19.275, below the prespecified 19.8 near-upper threshold but close to the bound descriptively. Sources: `v005/full_fit_weights.csv`, `v005/fold_fit_weights.csv`, and `v005/weight_fold_stability.csv`.
- VERIFIED: reference full-fit gaps were 6.33 pp across matched coherences (BCa 1.77–10.67) and 11.80 pp at zero coherence (1.60–22.77). These reproduce archived values 6.30 and 11.84 pp: new-minus-archived predicted contrasts were −0.028 and +0.032 pp at the cohort level. Sources: `v005/pulse_choice_gap_summary.csv` and `v005/reference_archive_reproduction_summary.csv`.
- VERIFIED: full-fit shared/timing gaps remained 6.14/6.24 pp; paired reductions from reference were only 0.19 pp (BCa 0.003–0.392; paired-t −0.048–0.428) and 0.09 pp (−0.111–0.529; paired-t −0.260–0.432). At zero coherence, full-fit changes were effectively zero. Source: `v005/pulse_choice_gap_reduction_summary.csv`.
- VERIFIED: out-of-fold shared/timing gaps remained 5.85/5.90 pp. Paired reductions were 0.68 pp (BCa 0.16–2.32; paired-t −0.33–1.69) and 0.63 pp (0.06–2.16; paired-t −0.47–1.73). At zero coherence, reductions were 0.72 and 0.64 pp, with paired-t intervals also crossing zero. Across the four matched Monte Carlo blocks, overall-coherence reductions ranged 0.49–0.97 pp for shared and 0.50–0.80 pp for timing. Sources: `v005/pulse_choice_gap_summary.csv`, `v005/pulse_choice_gap_reduction_summary.csv`, and `v005/pulse_choice_gap_by_mouse_coherence_block.csv`.
- VERIFIED: no-pulse inputs are exactly unchanged by pulse weights, but joint refitting changed predictions. Out of fold, mean absolute changes across no-pulse coherence cells were 0.67 pp/20.4 ms for shared and 0.60 pp/14.8 ms for timing; signed changes were 0.03 pp/2.0 ms and 0.02 pp/3.4 ms. Both extensions lost held-out likelihood on controls. Source: `v005/control_prediction_changes_summary.csv` and score components above.

## What didn't work
- Initial Hyak simulations failed because the local Figure 6C trial table was not mounted; fixed by tracking the exact 23,229 trial IDs (`4c52e1f`). The login-node watcher also attempted Singularity outside a compute node; that smoke was removed.
- Aggregation v002 represented all-zero penalty intervals as NaN. The final code returns [0,0] for degenerate intervals. A first corrected rerun (v003) stopped on a `timing` index/column collision; v004 fixed the tables, and v005 is identical scientifically with a more legible figure. Use v005.

## How to reproduce
```bash
.venv/bin/python -m scripts.ddm.power_lu_pulse_weight analyze \
  --sim-dir /mnt/data/processed/ddm/power_lu_pulse_weight_sim_2026-12-22_v1 \
  --output dissemination/power_lu_pulse_weight_2026-12-22/v005
```
Inputs/settings: `v005/analysis_settings.json`; exact Figure 5 and Figure 6C populations: `v001/analysis_contract.json` and `v001/figure6c_trial_ids.csv`.

## Caveats
- N=10 mice; late-pulse weights use six UW mice. BCa and paired-t sensitivity intervals differ for the small gap reductions, so do not treat those diagnostics as robust group effects.
- The choice-bias checks condition on simulated responses and remain Monte Carlo estimates. Four 50-repetition blocks show stable direction for the out-of-fold average-coherence reductions, but block variation is not negligible for 0% coherence.
- Pulse and no-pulse score components are diagnostics of the joint QMLE; the primary outcome is total held-out bits/trial.
- A pulse weight cannot identify why amplification might be useful. Here the weights themselves are not stably above one.
- Statistical and visualization workflow checks followed the repository's pinned Scientific Skills guidance (Kassis et al., 2026, arXiv:2609.00065v2).

## Open questions and next steps
- [ ] Author decision: include this as a reviewer-response null extension, not as support for pulse amplification.
- [ ] Commit the final analysis code, v005 outputs, report, and status update if approved.

