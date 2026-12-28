# Report: Comment 2 fast-error production results
Date: 2026-12-28   Agent: Codex   Base commit: 4b579df
Plan: plans/2026-12-22-fast-error-reviewer2.md

## Findings

- VERIFIED. For 9%, 18%, 36%, and 100% coherence the observed error-minus-correct RT differences were −126, −106, −154, and −468 ms, versus −6, −12, −42, and −254 ms in the Figure 5 winner. See `paired_rt_comparison_group.csv` and `observed_inference.csv` for the primary results, the minimum-count sensitivity, and the separate 100% contrast.
- VERIFIED. The matched guess-off comparison shifted these differences by +106, +194, +375, and +930 ms. All mice had slower errors in the guess-off scenario at each coherence. The response counts and branch-label fractions are in `simulation_response_counts_group.csv` and `guess_branch_fraction_group.csv`. The model's fast guesses produce its predicted faster errors.
- VERIFIED. All 120 fits passed checks, reported success, and terminated below the cap. The paired Z1-minus-Z0 gain was −0.001391 bits/trial (95% BCa −0.003534 to +0.000868), and 5/10 mice favored Z1. Source: `sz_fit_audit.csv` and `sz_fit_summary.json`.
- VERIFIED. In full-data refit simulations Z1 moved the four RT differences by +9, +15, +2, and +47 ms relative to Z0. Full-fit `sz` ranged 0–0.00145. Fitted `p_guess` rose from 18.64% to 19.15% with equal mouse weighting. These fixed-fit diagnostics and the held-out comparison answer separate questions. Source: `sz_paired_rt_differences_by_mouse.csv` and `sz_paired_full_parameters.csv`.

## Reproduction and caveats

See `dissemination/fast_error_2026-12-22/v003/RESULTS.md` for exact summarization commands and input folders. The winner simulation audit reuses the Comment 6-compatible reader. Fit hashes, stimulus input hashes, exact IDs, and repetition counts were verified for the 30 bundles. The initial exact RT equality check encountered floor dtype differences within 20 ns. The final check requires exact choices and response eligibility and accepts RT representation differences only at the floor. Archived trials, figures and fit files are preserved. The three primary observed contrasts do not pass Holm correction, and the 36% result in the minimum-count check uses a subset. The near-zero Z1 fits constrain conclusions to this matched refit and these trial inputs.
