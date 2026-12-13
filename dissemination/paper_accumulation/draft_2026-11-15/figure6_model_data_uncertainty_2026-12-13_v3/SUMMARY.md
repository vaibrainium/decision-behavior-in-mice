# Figure 6 model-data discrepancy uncertainty

This audit uses the selected Figure 6 all-trial model (`power_leak_urgency`) and exactly reproduces the notebook's within-mouse, schedule-count-weighted collapse of early, middle, and late pulse conditions. Mouse is the sampling unit (N = 10). Positive choice discrepancies mean that the observed rightward-minus-leftward pulse effect is larger than predicted; positive RT discrepancies mean that observed responses are slower than predicted.

## Results

- Across matched baseline coherences, the observed directional pulse-choice contrast exceeded the model prediction by 6.30 percentage points (95% mouse-bootstrap BCa CI, 2.06 to 10.47; 8/10 mice positive).
- Weighting matched coherences by their pulse-schedule counts gave essentially the same discrepancy: 6.27 percentage points (95% BCa CI, 2.08 to 10.52).
- At zero baseline coherence—the contrast already used in the Figure 7 audit—the observed-minus-predicted difference was 11.84 percentage points (95% BCa CI, 1.75 to 23.02; 7/10 mice positive). Its paired-t interval and signed-rank test are less decisive, so this single-coherence result should remain complementary rather than replace the curve-wide estimate.
- The mean pulse-RT discrepancy was 3.88 ms (95% BCa CI, -45.17 to 45.33), providing no evidence of a consistent signed RT mismatch at this aggregation level. Schedule weighting changed the point estimate to -16.16 ms but not the conclusion (95% BCa CI, -47.94 to 18.53).
- As a secondary check of the other Figure 6 RT panel, the equal-cell control RT discrepancy was 26.80 ms (95% BCa CI, -7.82 to 59.40).

These intervals quantify variation across mice while conditioning on the saved fixed-parameter, seed-0 predictions. They do not include parameter uncertainty or Monte Carlo uncertainty in the model predictions, and Figure 6 remains a descriptive full-fit check rather than held-out validation.

## Suggested Results text

The model reproduced mean response times without a consistent signed error at the cohort level: the observed-minus-predicted pulse-trial difference was 4 ms (95% BCa CI across 10 mice, -45 to 45 ms), and the corresponding control-trial difference was 27 ms (95% BCa CI, -8 to 59 ms). In contrast, the model systematically underestimated the directional effect of the pulse on choice. Across matched baseline coherences, the observed rightward-minus-leftward pulse separation exceeded the prediction by 6.3 percentage points (95% BCa CI, 2.1 to 10.5; 8 of 10 mice). At zero baseline coherence, the discrepancy was 11.8 percentage points (95% BCa CI, 1.8 to 23.0), consistent with the model-data mismatch examined in Figure 7. These intervals describe between-mouse uncertainty around fixed full-fit predictions and are not held-out goodness-of-fit tests.

## Reproduce

```bash
.venv/bin/python -m scripts.paper.figure6_model_data_uncertainty \
  --output dissemination/paper_accumulation/draft_2026-11-15/figure6_model_data_uncertainty_YYYY-MM-DD_vN
```

Exact inputs, estimands, hashes, bootstrap settings, and support counts are recorded in `manifest.json`. Detailed mouse-level and cell-level values are provided alongside `uncertainty_summary.csv`.
