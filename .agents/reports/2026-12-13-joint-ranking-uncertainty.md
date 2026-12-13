# Report: Joint all-trial model-ranking uncertainty
Date: 2026-12-13   Agent: Codex   Commit: `1981e49`
Plan: `plans/2026-12-13-joint-ranking-uncertainty.md`

## Question
Does the Figure 5 all-trial point-score advantage of `power_leak_urgency` over the restricted `power_ugm` competitor survive paired mouse-level uncertainty and repeated stochastic scoring of the joint cross-validation fits?

## Summary
The stored-score advantage is small: +0.000725 held-out bits/trial under equal mouse weighting. A paired 95% BCa bootstrap interval across 10 mice includes zero (-0.005755 to +0.004937), with 7/10 mice favoring the point-score leader. Fixed-parameter scoring at five independent simulation seeds retained the leader in 4/5 seeds; the five-seed mouse-averaged estimate was +0.001175 bits/trial (95% BCa CI, -0.002750 to +0.004089). The models should therefore be presented as weakly separated, not as evidence for a uniquely winning mechanism.

## Findings
- **VERIFIED:** Stored-score paired mean = +0.000725 bits/trial, median = +0.004251, SD = 0.008848, 7/10 mice positive, BCa 95% CI [-0.005755, +0.004937]. Source: `dissemination/paper_accumulation/draft_2026-11-15/joint_ranking_uncertainty_2026-12-13_v1/paired_uncertainty.csv`, row `stored_seed_12345`; script `scripts/paper/joint_ranking_uncertainty.py`; commit `1981e49`.
- **VERIFIED:** Five-seed within-mouse average = +0.001175 bits/trial, median = +0.001805, SD = 0.005784, 7/10 mice positive, BCa 95% CI [-0.002750, +0.004089]. Same source, row `five_seed_mean`.
- **VERIFIED:** The equal-mouse ranking favored `power_leak_urgency` at four seeds and `power_ugm` at one. Seed-wise differences were +0.000776, +0.000937, +0.003894, +0.002001 and -0.001735 bits/trial for seeds 12345, 23456, 34567, 45678 and 56789. Source: `.../joint_ranking_uncertainty_2026-12-13_v1/seed_ranking.csv`.
- **VERIFIED:** All 500 planned cells were scored: 10 mice x 5 folds x 2 families x 5 seeds, with 15 simulation repetitions per likelihood evaluation and fixed fitted parameters. Source: `.../fold_scores.csv.gz` and `manifest.json`.
- **VERIFIED:** Recomputed seed-12345 fold NLLs differed from stored values by at most 0.5275 NLL, consistent with stochastic/cache-level likelihood evaluation differences and far below the between-seed variation being audited. Source: `.../stored_score_reproduction.csv` and `manifest.json`.

## What didn't work
- The prior pulse-only multiseed audit could not answer this question because it used different fit domains and model families; it was not reused as evidence for the all-trial ranking.
- A single stored simulation seed does not adequately characterize numerical ranking stability here: one of five independent rescoring seeds reversed the point ranking.

## How to reproduce
From repository commit `1981e49` (the analysis manifest records the pre-analysis base commit `7500f1f`):

```bash
.venv/bin/python -m scripts.paper.joint_ranking_uncertainty \
  --output dissemination/paper_accumulation/draft_2026-11-15/joint_ranking_uncertainty_YYYY-MM-DD_vN
```

The completed output is `dissemination/paper_accumulation/draft_2026-11-15/joint_ranking_uncertainty_2026-12-13_v1/`. The script refuses to overwrite an existing directory. Syntax and output coverage were checked with `python -m py_compile` and assertions for 500 unique mouse x fold x family x seed rows.

## Caveats
- N = 10 mice; the interval is necessarily broad. Folds and seeds were averaged within mouse and were not treated as independent biological samples.
- The primary interval is a 100,000-resample BCa bootstrap over paired mouse differences (bootstrap seed 20261213). Percentile and paired-t sensitivity intervals also include zero.
- Rescoring holds parameters fixed. It measures Monte Carlo/numerical stability of prediction scores, not uncertainty from refitting, animal sampling beyond these mice, or the broader model-selection search.
- These are post-selection comparisons of the top two point-ranked candidates. The interval should not be interpreted as a preregistered confirmatory test.

## Open questions and next steps
- [ ] Replace the manuscript XXX with the scoped Results language in `.../joint_ranking_uncertainty_2026-12-13_v1/SUMMARY.md`.
- [ ] Decide whether Figure 5 should visually mark these two candidates as weakly separated or reserve the uncertainty statement for the caption/results.
