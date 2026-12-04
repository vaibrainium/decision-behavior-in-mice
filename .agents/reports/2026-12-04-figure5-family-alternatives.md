# Report: Figure 5 factorial and family-level alternatives
Date: 2026-12-04   Agent: Codex   Commit: `73ba5c0`
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can the 42 all-trial model candidates be shown without an unreadable full ranking while preserving the distinction between a crossed core model space and special-purpose variants?

## Summary
The separate Figure 5 alternatives notebook now provides complementary core and non-core views without changing canonical Figure 5. The core is a fitted-`sᵥ` heatmap crossing four input mappings with five accumulation dynamics; all no-`sᵥ`, power-law-integrator and special-purpose candidates move to a grouped companion. A compact family-level view suppresses individual names, retains every candidate as a dot, and explicitly marks the winning core model with a black diamond and vertical reference line.

## Findings
- VERIFIED: the all-trial table contains 42 candidates; 19 enter the fitted-`sᵥ`, non-power-law heatmap and 23 enter the non-core companion. Source: `notebooks/paper_figures/figure05_model_comparison_alternatives.ipynb`, cells `e0a8c9d9` and `all-trial-special-variants-panel`; source tables `model_ic_summary_2026-11-12_rescored.csv` and `model_ic_per_mouse_2026-11-12_rescored.csv` loaded by the notebook.
- VERIFIED: `power_leak_urgency` is the best all-trial candidate under both equal-mouse held-out joint bits/trial and BIC and is the black-diamond/reference-line model in the family view. Source: notebook load assertions and `all-trial-family-comparison-panel`.
- VERIFIED: the seven non-core families contain 7 no-drift-variability, 1 power-law-integrator, 2 pulse-weighting, 2 guess-mechanism, 1 wide-leak-bound, 8 alternative-decision-rule and 2 published-implementation candidates. Source: family counts rendered by `all-trial-family-comparison-panel`.
- VERIFIED: all notebook code cells compile with the repository `.venv`; the three new all-trial views render to revisioned SVG and PNG files below `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/figure05_alternatives/panels/`. No model fit or score was recomputed.

## What didn't work
- A single factorial grid with marker shapes for fitted versus absent `sᵥ` became hard to read and mixed cleanly crossed candidates with one-off hypotheses.
- Long row and colorbar labels clipped at manuscript width in early renders; the heatmap and grouped family view replaced that layout.

## How to reproduce
Open `notebooks/paper_figures/figure05_model_comparison_alternatives.ipynb` with the repository `.venv` kernel and run top-to-bottom. The relevant final cells are `e0a8c9d9`, `all-trial-special-variants-panel`, and `all-trial-family-comparison-panel`. Exports are non-overwriting and receive the next `_vNNN` suffix.

## Caveats
The candidate set is not a balanced factorial experiment: one fitted-`sᵥ` core cell is absent, and the 23 non-core candidates deliberately test heterogeneous assumptions. Family medians and ranges are descriptive summaries of tested models, not inferential estimates or evidence-weighted family comparisons.

## Open questions and next steps
- [ ] Decide whether the core heatmap and compact family view replace the complete 42-model ranking in the main figure or remain supplementary.
- [ ] If adopted, add fixed panel letters and integrate the selected views into the canonical Figure 5 composite.
