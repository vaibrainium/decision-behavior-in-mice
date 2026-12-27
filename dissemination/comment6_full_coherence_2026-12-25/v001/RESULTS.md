# Comment 6 — Full-coherence errors and model comparison

At ±100% programmed coherence, the observed no-pulse data contained 622 errors among 4,529 responses. The equal-mouse error rate was 16.3% in the data and 17.9% for fixed-fit simulations from the Figure 5 winner. The simulator assigned 59.4% of those errors to fast guesses with equal mouse weighting. Across the original trial set, the simulations yielded 625.3 expected full-coherence errors per run, including 412.9 assigned to fast guesses. Full-coherence errors accounted for 16.6% of all simulated fast guesses with equal mouse weighting. All branch assignments are model estimates. [Direction-level counts](full_coherence_by_direction.csv) · [Guess attribution](guess_equal_mouse_summary.csv)

Removing ±100% programmed baseline coherence excluded 4,529 no-pulse and 1,538 pulse trials and retained 19,426 trials on the original folds. All 2,100 refits passed the identity, trial-count, settings, and held-out score checks. All reported optimizer success and none reached the iteration cap. [Fit audit](reduced_fold_fit_audit.csv) · [Trial inventory](joint_trial_folds.csv) · [Fold counts](fold_counts.csv)

| Analysis | First-ranked family | Original winner rank | Original winner minus Power UGM (bits/trial) |
|---|---|---:|---:|
| Archived fits, all test trials | `power_leak_urgency` | 1 | +0.00073 |
| Archived fits, reduced test trials | `norm_ugm` | 16 | −0.00286 |
| Reduced refits, reduced test trials | `power_ugm` | 8 | −0.00356 |

Scores give each mouse equal weight and weight folds within each mouse by the number of held-out trials. The original winner’s margin over `power_ugm` fell by 0.00429 bits/trial from the archived to the reduced refit comparison, and fell in 8 of 10 mice. After refitting, `power_ugm` led the original winner in 6 of 10 mice, with a mean advantage of 0.00356 bits/trial (descriptive paired 95% t interval −0.00239 to 0.00951). It led the reduced runner-up, `norm_ugm`, by 0.00083 bits/trial. Exclusion changed the rank ordering, while the size and mouse-to-mouse variability of the margins leave the stability of the new ranking uncertain. [Group rankings](group_rankings.csv) · [Per-mouse scores](per_mouse_scores.csv) · [Paired margins](winner_paired_margins.csv)

The matched CPU scoring-only check of the five leading archived families also reversed the pairwise ranking. The original winner’s margin over `power_ugm` changed from +0.00078 to −0.00277 bits/trial with fixed parameters. [Matched CPU comparison](fixed_reduced_top5_summary.csv)

Collected from `/mnt/data/processed/ddm/fits_comment6_no_full_coherence_2026-12-25_v1` with `.venv/bin/python -m scripts.ddm.comment6_reduced_cv --collect` at checkout `947c38d`. The archived scores and original fit hashes are recorded in the fit audit. [Hyak workflow](RUN_ON_HYAK.md)
