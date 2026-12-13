# Joint all-trial model-ranking uncertainty

The comparison is `power_leak_urgency - power_ugm`; positive held-out bits/trial favors the Figure 5 leader. The biological sampling unit is mouse (N = 10). Cross-validation folds and simulator seeds are repeated measurements, not independent samples.

## Result

- Original stored scores: mean paired difference = 0.000725 bits/trial; 95% BCa bootstrap CI across mice, [-0.005755, 0.004937]; 7/10 mice favored `power_leak_urgency`.
- Five-seed fixed-parameter rescore: mean paired difference = 0.001175 bits/trial; 95% BCa CI, [-0.002750, 0.004089]; 7/10 mice favored `power_leak_urgency`.
- Seed-wise equal-mouse ranking: `power_leak_urgency` ranked higher in 4/5 seeds. Seed-wise differences ranged from -0.001735 to 0.003894 bits/trial.

The point ranking is therefore weak rather than decisive: its direction is usually reproduced under repeated simulation scoring, but it is not stable in every seed and the mouse-level confidence interval includes zero.

## Suggested Results text

The power-law leaky accumulator with urgency had the highest point estimate of held-out predictive performance, but its advantage over the restricted power-law short-memory leak-plus-urgency (UGM) variant was small and uncertain (mean paired difference, 0.0007 bits/trial; 95% BCa CI across 10 mice, -0.0058 to 0.0049; 7 of 10 mice favored the leading model). Re-evaluating the fixed cross-validation fits with five independent simulation seeds preserved the same ranking in four of five seeds; after averaging scores across seeds within mouse, the difference remained small (0.0012 bits/trial; 95% BCa CI, -0.0028 to 0.0041). Thus, Figure 5 identifies a leading fitted candidate by point score, but does not establish a reliable predictive separation between these two closely related models.

## Reproduce

From repository commit `7500f1f`:

```bash
.venv/bin/python -m scripts.paper.joint_ranking_uncertainty \
  --output dissemination/paper_accumulation/draft_2026-11-15/joint_ranking_uncertainty_2026-12-13_v1
```

The script refuses to overwrite an existing output directory. The five rescoring seeds and all inference settings are recorded in `manifest.json`.
