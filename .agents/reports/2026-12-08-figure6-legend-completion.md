# Report: Figure 6 legend completion
Date: 2026-12-08   Agent: Codex   Commit: `6a79c95`
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Why did the Figure 6 legend appear incomplete, and what entries are required to decode all plotted marks?

## Summary
VERIFIED: the prior standalone legend was clipped at both horizontal edges and described direction markers and model points but not the dotted observed-RT connections or SEM ribbons. The revised legend contains seven entries, fits within its 180-mm export without clipping, and is also used in the assembled Figure 6.

## Findings
- VERIFIED: the legend now identifies control data, left-pulse data, right-pulse data, observed RT (dotted), mouse SEM (bars/ribbons), control prediction, and pulse prediction (direction color). Source: `notebooks/paper_figures/selected_figures_pdf_layout.ipynb`, Figure 6 helper and panel cells; standalone export `individual_panel_exports/figure06/figure06_legend_v010.svg`.
- VERIFIED: the current editable collection is `editable_panel_svg_sets/set_v008/`; its manifest maps `figure06_legend.svg` to `figure06_legend_v010.svg`, and all seven labels remain editable SVG text.
- VERIFIED: all 44 notebook code cells execute successfully; no data, model predictions, fits, axes, or scientific values changed. Command: `MPLBACKEND=Agg .venv/bin/python` sequential execution of every code cell in `selected_figures_pdf_layout.ipynb`.

## What didn't work
- A four-column, 28-mm-high first revision restored all entries but still clipped the long pulse-prediction label. Three columns, shorter wording, and a 34-mm canvas resolved the clipping.

## How to reproduce
Open `notebooks/paper_figures/selected_figures_pdf_layout.ipynb` with the project `.venv` kernel and run the Figure 6 setup, helper, individual-panel, and composite cells. The standalone legend is saved by the Figure 6 individual-panel cell and collected by the final editable-SVG cell.

## Caveats
The generic pulse-prediction legend handle is gray because the actual pulse prediction adopts the pulse-direction color in each curve; the label states this explicitly.

## Open questions and next steps
- [ ] Author confirms the seven-entry legend wording and ordering.

