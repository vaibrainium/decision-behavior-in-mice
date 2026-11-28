# Report: Transient-channel pulse model
Date: 2026-11-28   Agent: Codex   Commit: 979fef9
Plan: plans/2026-11-20-transient-channel.md

## Question
Does adding a signed high-pass transient channel to the normalized UGM/no-sv pulse model improve held-out choice–RT prediction and explain the early low-coherence pulse residual without degrading control predictions?

## Summary
The transient family fails both pre-specified tier A and exploratory tier A2. Across 10 mice its five-seed held-out joint score changes by only -1.72 NLL in total, with no mouse meeting either reliability threshold and no cohort improvement. The PSUIM6/7 early-pulse residuals do not shrink. The control choice-excess guardrail improves, but that full-fit benefit does not generalize to held-out pulse trials. Retain `pulse_norm_ugm_no_sv`; Figure 6 remains unchanged.

## Findings
- VERIFIED: all 60 fit files are present and readable (10 mice x pcv0-4 plus full pulse). Inputs: `/mnt/data/processed/ddm/fits_pulse_norm_transient_ugm/`; table: `scripts/slurm/tasks_2026-11-21_transient.csv`.
- VERIFIED: total held-out delta NLL (transient minus baseline; lower is better) is -1.719 across mice: choice +1.391 and RT -3.110. Zero of 10 mice passes strict rule 1; zero passes A2 rule 1. Among the eight non-special mice, median delta NLL is +0.004, Wilcoxon p=1.0, with 4/8 negative. Source: `transient_score_2026-11-28/criteria_per_mouse.csv` and `criteria_summary.csv`.
- VERIFIED: PSUIM6 residual is 5.688 pp versus 5.704 pp baseline; PSUIM7 is 9.697 pp versus 9.559 pp baseline. Thus neither the 50% A nor 75% A2 shrinkage rule passes. Source: same criteria files.
- VERIFIED: mechanism rule fails. PSUIM6 has full-fit `fe_h=1.36e-05` and only 1/5 folds above 0.05; PSUIM7 has full-fit `fe_h=0.715` but only 2/5 folds above 0.05. Source: fit pickles and criteria table.
- VERIFIED: mean control choice-excess improves from 282.651 to 255.279 (change -27.373); the control guardrail passes and A2 is not flagged. This is descriptive out-of-domain scoring of the full pulse fit, not evidence of held-out pulse improvement. Source: `control/cells.csv.gz` and criteria summary.
- VERIFIED: scoring coverage is complete: two families, 10 mice, five seeds; 250 reproduction rows per family (10 mice x five folds x five seeds). Independent table checks passed.
- CAVEAT: recomputed-minus-stored fold NLL reflects Monte Carlo rescoring noise (transient mean -0.629, max absolute 18.713; baseline mean -0.700, max absolute 19.508). The comparable distributions across paired families support the common-seed delta comparison, but individual fold reproduction is not exact. The exact fixed-parameter `fe_h=0` identity was established in the earlier profile (commit e4bdc8d).

## What didn't work
- A fixed-parameter profile had shown that increasing `fe_h` could move the early pulse prediction in the desired direction. Joint refitting mostly suppressed the parameter to zero and did not reduce the target residual.
- PSUIM7's full fit uses a nonzero transient channel and improves control choice excess, but its effect is not stable across folds and does not improve the early-pulse residual.

## How to reproduce
Environment: repository `.venv`, CPU Numba, five seeds 12345, 23456, 34567, 45678, 56789.

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -W ignore -m scripts.paper.score_transient_fits \
  --output dissemination/paper_accumulation/draft_2026-11-15/transient_score_2026-11-28
OPENBLAS_NUM_THREADS=1 .venv/bin/python -W ignore -m scripts.paper.score_transient_criteria \
  dissemination/paper_accumulation/draft_2026-11-15/transient_score_2026-11-28
```

Scoring code and output tables: commit 979fef9.

## Caveats
- Group claims use mice as the sampling units (10 total; eight in the cohort test after the pre-specified PSUIM6/7 split), so precision is limited.
- The tested transient is one signed high-pass implementation; failure does not exclude every possible sensory transient or attention model.
- The pulse data are filtered/responded-only according to the existing input set; this analysis does not address informative trial removal.

## Open questions and next steps
- [x] Retain normalized UGM/no-sv as the pulse-only predictive winner.
- [x] Leave Figure 6/7 winner panels unchanged.
- [ ] Present the persistent early-pulse mismatch as a model limitation/constraint rather than adding another post hoc mechanism.
