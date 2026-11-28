# Plan: Figure-by-figure paper review
Status: active
Created: 2026-11-28 by Codex
Related reports: reports/2026-11-28-figure-review-framework.md

## Goal
Review and finalize each main figure sequentially, with artwork, caption, Results, Methods, source support, and inferential language aligned to the approved paper framework.

## Context
Current review set is indexed in `dissemination/paper_accumulation/draft_2026-11-15/eight_figure_review_2026-11-25/README.md`. Figures 1–4 have prior accepted versions; Figures 5–7 require final story selection. Work occurs on branch `figure-review-2026-11-28`.

## Assumptions
- Begin with Figure 1 and proceed sequentially unless the author redirects.
- Preserve accepted analyses unless review finds a scientific, provenance, or communication problem.
- Show previews directly in chat after material artwork changes.

## Steps
- [x] 0. Add one editable source-data-driven notebook per main figure. Figure 1 is direct-data; Figures 2–7 mirror the current plotting code and identify versioned fit/bootstrap dependencies. All seven execute without refitting decision models.
- [x] 0b. Add one independent export cell per subfigure. Save live Matplotlib panels as editable-text SVG plus directly rendered 600-dpi PNG; preserve Figure 3's native panel SVG/PNG artifacts until its assembly panels are rebuilt directly.
- [ ] 1. Review Figure 1 panel by panel; reconcile caption, Results, Methods, N, filtering, and fit/model legend.
- [ ] 2. Review Figure 2 panel by panel and finalize conceptual model labels.
- [ ] 3. Review Figure 3 control-model evidence and select the comparison-metric alternative.
- [ ] 4. Review Figure 4 pulse-effect evidence and sensitivity language.
- [ ] 5. Review/select Figure 5 model-comparison scope.
- [ ] 6. Review/select Figure 6 fitted-model display.
- [ ] 7. Review Figure 7 predictive checks and limitation framing.
- [ ] 8. Verify the complete figure sequence, cross-references, captions, source manifests, and manuscript consistency.

## Out of scope
New experimental data, new unconstrained model families, or changing raw data. Any new analysis must be separately justified and versioned.

## Log
- 2026-11-28: Author requested a clean branch and sequential figure review under the approved framework; branch created and Figure 1 review started.
- 2026-11-28: Author requested an editable notebook for every figure. Adopted one notebook per main figure, with variants grouped in Figures 5–7; notebooks expose normalized panel rectangles and export only to a separate manual-output directory. Figure 1 notebook added as the template.
- 2026-11-28: Author rejected exported panel CSVs as notebook inputs because they can become stale. Notebook standard revised: recompute from canonical processed data or call versioned analysis loaders; exported panel CSVs are provenance outputs only. Figure 1 refactored accordingly.
- 2026-11-28: Existing author notebooks/config inspected. Standardized new figure notebooks on `dir_config`, IPython autoreload, direct analysis/helper cells, and one notebook per numbered figure. Figures 5–7 keep selectable alternatives within a single notebook; notebooks are created during review to avoid freezing obsolete panel definitions.
- 2026-11-28: Author requested all notebooks now rather than creating them sequentially. Scope changed to generate Figures 2–7 from the current plotting sources, keep variants inside Figures 5–7, and validate them without rerunning expensive fits.
- 2026-11-28: Notebook suite complete and execution-validated. Figures 5–7 retain alternatives inside one notebook; all manual exports use non-overwriting revision tags. Next step returns to Figure 1 panel review.
- 2026-11-28: Author requested one save cell per subfigure. Added a notebook-infrastructure step before resuming panel review; individual panel revisions must be independently tagged and must not overwrite prior exports.
- 2026-11-28: Added and visually validated 28 independent panel export cells. Twenty-four live Matplotlib panels render directly at 600 dpi with editable-text SVG; four Figure 3 panels copy native SVG/PNG pairs without resampling. Unrelated axes/legends are temporarily hidden for clean composite-panel exports and restored afterward.
