# Report: Completed Comment 6 reduced-coherence comparison
Date: 2026-12-27   Agent: Codex   Base commit: 947c38d
Plan: plans/2026-12-25-comment6-full-coherence.md

## Findings

- VERIFIED. The collector accepted 2,100 distinct fits, all successful and below the iteration cap. Refit held-out joint scores and original-fit reduced scores were finite. The fit audit verifies the archived fit hash, retained train/test trial-ID hashes, counts, repetitions and iteration limits. The trial inventory independently reproduced the fold counts and confirmed no programmed ±100% baselines were retained. Of 25,493 joint trials, 19,426 were retained.
- VERIFIED. The original Figure 5 winner led `power_ugm` by 0.000725 bits/trial on the archived scores. Its margins versus the same alternative were −0.002861 for fixed fits on reduced test sets and −0.003563 after refitting. The original winner’s ranks were 1, 16 and 8 across these conditions. The reduced refit winner was `power_ugm`, ahead of `norm_ugm` by 0.000831 bits/trial. Source: `group_rankings.csv` and `winner_paired_margins.csv`.
- VERIFIED. After refitting, six mice favored `power_ugm` over the original winner. The 95% paired t interval for the advantage was −0.00239 to 0.00951 bits/trial. Source: for the `refit_reduced` and `power_ugm` rows of `winner_paired_margins.csv`, negate the margins, count positive entries and compute `scipy.stats.t.interval(.95, len(v)-1, loc=v.mean(), scale=v.sem())` on the per-mouse series `v`. The interval is descriptive.

## Reproduction and caveats

Run `.venv/bin/python -m scripts.ddm.comment6_reduced_cv --collect` from the repo root with the transferred fit directory below `/mnt/data/processed/ddm/`. Outputs are in `dissemination/comment6_full_coherence_2026-12-25/v001/`, including `RESULTS.md`. The first transfer held 1,906 outputs and the collector stopped with an exact missing list. The Hyak retry supplied the remaining 194. The reviewer reply summarizes the score reversal and the variability across mice. The archived Figure 5 outputs are preserved. The post-exclusion ranking is conditional on these trials and candidates.
