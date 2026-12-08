# Report: Figure 5B model-score redesign
Date: 2026-12-07   Agent: Codex   Commit: `6a79c95`
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can the 42 all-trial candidates be shown as a compact model-lineage and aligned score panel matching the author's reference layout?

## Summary
VERIFIED: Figure 5B now uses a dedicated full-width lineage-and-score layout rather than the distorted generic export. Six colored construction families feed globally bits-ranked leaves; held-out bits/trial and BIC share the same row order. Each family name connects to its lineage with a straight horizontal leader before any vertical branch, and the `power_leak_urgency` winner is traced in black and marked by diamonds in all three columns.

## Findings
- VERIFIED: The panel contains all 42 candidates, sorted from best to worst by equal-mouse held-out joint bits/trial. Source: `notebooks/paper_figures/selected_figures_pdf_layout.ipynb`, cell `figure05-compact-model-score`; input tables loaded by the Figure 5 setup cells.
- VERIFIED: `power_leak_urgency` remains the best candidate under both held-out bits/trial and BIC; no score, fit, or ranking was changed. Source: assertions in the same notebook cell and successful 44-cell execution.
- VERIFIED: The current standalone exports are `individual_panel_exports/figure05/figure05_B_v011.svg` and `.png`; the SVG is also collected as `editable_panel_svg_sets/set_v007/figure05_B.svg` with editable text.
- VERIFIED: The panel retains 9-pt rank/tick/family labels and 10-pt axis labels, formats BIC ticks as 141K–143K, and uses a 180 × 170 mm canvas. Source: notebook drawing and export cells.

## What didn't work
- Applying the generic all-panel typography to the older tall lineage diagram produced clipped family labels, a crossed winner label, colliding BIC tick labels, and an overlong footer.
- The first compact render still clipped family names and used full six-digit BIC ticks. Increasing the tree's label allocation, masking the winner label, and using thousands formatting resolved those issues.
- The first family connectors used a single elbow from label height to the family centroid, making the label-to-line segment appear L-shaped. Splitting this into a horizontal leader plus a separate endpoint trunk reproduced the author's requested lineage-key geometry.

## How to reproduce
Open `notebooks/paper_figures/selected_figures_pdf_layout.ipynb` with the repository `.venv` kernel and run through the Figure 5 panel cell, or execute all code cells sequentially with `MPLBACKEND=Agg .venv/bin/python` as documented in `reports/2026-12-06-selected-figures-pdf-layout.md`.

## Caveats
The lineage branches organize the tested candidate set; they are not an evolutionary history or a balanced factorial model comparison. Family colors identify construction groups, while rank is determined only by held-out bits/trial.

## Open questions and next steps
- [ ] Author reviews the compact Figure 5B artwork and requests any final spacing or label changes.
- [ ] Reconcile the final Figure 5 caption with the lineage-family definitions.
