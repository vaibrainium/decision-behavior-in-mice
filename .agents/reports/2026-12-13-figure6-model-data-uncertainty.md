# Report: Figure 6 model-data discrepancy uncertainty
Date: 2026-12-13   Agent: Codex   Commit: `1c2b452`
Plan: `plans/2026-12-13-figure6-model-data-uncertainty.md`

## Question
What are the mouse-level confidence intervals for the observed-minus-predicted pulse-choice contrast and response-time differences in the selected Figure 6 all-trial model overlay?

## Summary
The selected `power_leak_urgency` model systematically underpredicts the directional pulse effect on choice. Across matched baseline coherences, the observed rightward-minus-leftward pulse separation exceeds the model prediction by 6.30 percentage points (95% BCa CI across 10 mice, 2.06 to 10.47). Mean pulse RT is closely centered on the prediction at this aggregation level (+3.88 ms, 95% BCa CI -45.17 to 45.33); the secondary control RT discrepancy is +26.80 ms (95% BCa CI -7.82 to 59.40). These intervals condition on saved seed-0, fixed-parameter simulations and do not convert the descriptive full-fit overlay into held-out validation.

## Findings
- **VERIFIED:** Primary choice discrepancy = +6.2991 percentage points, 95% BCa CI [+2.0642, +10.4658], median +6.7614, SD 7.1828, 8/10 mice positive. The estimand is the equal mean across matched coherences of observed minus predicted `[P(right | right pulse) - P(right | left pulse)]`. Source: `dissemination/paper_accumulation/draft_2026-11-15/figure6_model_data_uncertainty_2026-12-13_v3/uncertainty_summary.csv`, `per_mouse_discrepancies.csv`; script `scripts/paper/figure6_model_data_uncertainty.py`; commit `1c2b452`.
- **VERIFIED:** Schedule-weighted choice sensitivity = +6.2749 percentage points, 95% BCa CI [+2.0815, +10.5185]. Same source.
- **VERIFIED:** At zero baseline coherence, matching the pre-existing Figure 7 display definition, the choice discrepancy = +11.8360 percentage points, 95% BCa CI [+1.7520, +23.0198], 7/10 mice positive. Its paired-t interval includes zero and exact signed-rank p = .084, so it is complementary rather than the primary inference. Same source.
- **VERIFIED:** Primary pulse RT discrepancy = +3.8828 ms, 95% BCa CI [-45.1666, +45.3264], median +1.4567, 5/10 mice positive. The schedule-weighted sensitivity is -16.1627 ms, 95% BCa CI [-47.9363, +18.5316]. Same source.
- **VERIFIED:** Secondary control RT discrepancy = +26.7979 ms, 95% BCa CI [-7.8188, +59.4022]. Same source.
- **VERIFIED:** The analysis contains 296 timing-collapsed pulse rows (148 observed and 148 predicted) and 168 control rows (84 observed and 84 predicted), with exact observed/model support across 10 mice. The pulse collapse independently reproduces the previously exported Figure 6 `mouse_cells.csv` within 1e-12 floating-point tolerance. Source: `timing_collapsed_pulse_cells.csv`, `control_cells.csv`; independent reconstruction command run 2026-12-13.

## What didn't work
- An exact dataframe equality assertion initially failed only because CSV round-trip floating-point representations differed at approximately machine precision. Rechecking with absolute tolerance 1e-12 confirmed exact numerical reproduction for analysis purposes.
- The first two versioned runs lacked, respectively, the pre-existing zero-coherence choice definition and the secondary control RT interval. They were retained temporarily in `/tmp` and superseded by v3; neither was committed or used for reporting.

## How to reproduce
From repository commit `1c2b452`:

```bash
.venv/bin/python -m scripts.paper.figure6_model_data_uncertainty \
  --output dissemination/paper_accumulation/draft_2026-11-15/figure6_model_data_uncertainty_YYYY-MM-DD_vN
```

Input: `dissemination/figures/qc/fit_browser_2026-11-12_v7.json`, SHA-256 `2573e51db626e7240b5b336f52d1fd6c60b717bed4e5d723a789180beebd4498`. The script refuses overwrite. Syntax, unique support, row counts, and primary numerical outputs were checked after generation; exact settings and hashes are in `manifest.json`.

## Caveats
- N = 10 mice. The primary intervals use 100,000-resample BCa bootstraps across mouse-level discrepancies (seed 20261213). Coherence cells, timing cells, trials, and simulation repetitions are not independent samples.
- Choice is averaged equally across matched coherences after the exact Figure 6 schedule-weighted timing collapse. Schedule weighting across coherences gives the same conclusion.
- The zero-coherence BCa interval excludes zero, but paired-t and signed-rank sensitivity results are less decisive; do not overstate that secondary single-coherence estimate.
- Predictions are saved full-fit summaries with 30 repetitions at seed 0 and four-decimal precision. The intervals quantify between-mouse uncertainty conditional on these fixed predictions; they omit parameter and model Monte Carlo uncertainty.
- Figure 6 remains a descriptive fit check. Model-selection evidence comes from held-out scores in Figure 5, not these discrepancy intervals.

## Open questions and next steps
- [ ] Replace the manuscript XXX using the scoped wording in `.../figure6_model_data_uncertainty_2026-12-13_v3/SUMMARY.md`.
- [ ] Decide whether the choice-discrepancy interval belongs in the Figure 6 caption or Results only; Figure 7 already visualizes the pulse-effect mismatch.
