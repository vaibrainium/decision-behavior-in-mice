# Report: Comment 5 matched predictive check
Date: 2026-12-25   Agent: Codex   Base commit: 58d55f2
Plan: plans/2026-12-25-comment5-predictive-check.md

## Question
Do the Figure 5 winner and its refitted zero-leak counterpart reproduce pulse onset and response-delay effects?

## Findings
- VERIFIED. Both variants and all twenty source fits were checked against the joint 25,493-trial domain and Figure 5 family registry. Both model preparations reproduced the archive observed selections.
- VERIFIED. Observed onset slope was −5.40 coherence points per stage. The leaky and zero-leak slope means were approximately 0 and +0.22. The zero-leak fit had lower three-stage RMSE in both seeds.
- VERIFIED. The observed exponential estimate was 1.112 s. The simulated time constants were 0.241 s with leak and 0.267–0.284 s with zero leak. Both predictions reversed too strongly late. Normalized RMSE of the seed-mean curve was 1.57 with leak and 1.18 with zero leak.

## Reproduction and caveats
All numbers, exact fit paths, code and input hashes, simulation settings, and reproduction commands are in `dissemination/comment5_predictive_check_2026-12-25/v001/COMMENT5.md` and its companion tables. The new simulations used the same CPU backend for both models. The archived winner onset simulation reproduced to numerical precision. The persistence archive used CUDA. The exponential is descriptive and cannot represent late reversals. The model curves check full-data fits.
