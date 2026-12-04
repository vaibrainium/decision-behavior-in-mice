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
- [ ] 0c. Replace the rejected crop-based subfigure workflow with notebook-native standalone panels. Each notebook must contain its plotting transformations and panel code, render every panel as its own Figure/Axes, and export that canvas directly rather than cropping an assembled figure. The composite must be constructed only after all standalone panel cells.
  - [x] Figure 1 notebook-native panels and final composite.
  - [x] Figure 2 notebook-native panels and final composite.
  - [x] Figure 3 notebook-native panels and final composite.
  - [x] Figure 4 notebook-native panels and final composite.
  - [x] Figure 5 notebook-native panels/variants and final composites.
  - [ ] Figure 6 notebook-native panels/variants and final composites.
  - [ ] Figure 7 notebook-native panels/variants and final composites.
- [ ] 1. Review Figure 1 panel by panel; reconcile caption, Results, Methods, N, filtering, and fit/model legend.
- [ ] 2. Review Figure 2 panel by panel and finalize conceptual model labels.
- [x] 2a. Standardize the finalized model abbreviations across active presentation sources using one legacy-ID-to-display-label map; preserve immutable fit IDs, filenames, and archived provenance.
- [ ] 3. Review Figure 3 control-model evidence and select the comparison-metric alternative.
- [ ] 4. Review Figure 4 pulse-effect evidence and sensitivity language.
- [ ] 5. Review/select Figure 5 model-comparison scope.
- [ ] 6. Review/select Figure 6 fitted-model display.
- [ ] 7. Review Figure 7 predictive checks and limitation framing.
- [ ] 8. Verify the complete figure sequence, cross-references, captions, source manifests, and manuscript consistency.

## Out of scope
New experimental data, new unconstrained model families, or changing raw data. Any new analysis must be separately justified and versioned.

## Log
- 2026-12-03: Added a pulse-only factorial model-space matrix to the separate Figure 5 alternatives notebook. Rows encode input mapping, columns accumulation dynamics, marker shape drift-variability status, and two aligned panels encode the original held-out bits/trial and BIC scores. Missing combinations remain blank. Canonical Figure 5 unchanged.
- 2026-12-03: Added the matching all-trial factorial matrix for the 25 candidates that form a clean input-mapping × dynamics × drift-variability design. The remaining 17 special-purpose candidates stay in the complete ranking rather than being forced into the grid. Within the core matrix, `power_leak_urgency` is best by both held-out bits/trial and BIC. Canonical Figure 5 remains unchanged.
- 2026-12-03: Added an exploratory companion panel for all 17 candidates outside the all-trial factorial grid. It groups the candidates as pulse-weighting, guess-mechanism, wide-leak-bound, alternative-decision-rule, and published-implementation variants, while plotting the original held-out bits/trial and BIC against the best score among all 42 candidates. Canonical Figure 5 remains unchanged.
- 2026-12-03: At user request, simplified the all-trial core to a heatmap of the 19 fitted-`sᵥ`, non-power-law candidates. Moved all no-`sᵥ` and power-law-integrator candidates into the companion panel, which now contains 23 models in seven grouped families. Canonical Figure 5 remains unchanged.
- 2026-12-04: Added a separate family-level all-trial comparison cell. It suppresses individual model names, removes the x-grid, shows candidates as dots with family range and median summaries, and includes the overall winning `power_leak_urgency` core model as a black diamond. The detailed 23-model panel and canonical Figure 5 remain unchanged.
- 2026-12-04: Added a thick vertical black reference at the winning core model's held-out bits/trial and BIC scores in the family-level comparison; retained its black-diamond row for direct identification.
- 2026-12-04: Added a separate 42-candidate model-lineage experiment to the Figure 5 alternatives notebook. A root-to-family-to-subfamily-to-leaf tree replaces the long legend; aligned bits/trial and BIC columns retain every model, and a black path/diamonds/reference lines trace the `power_leak_urgency` winner. Canonical Figure 5 remains unchanged.
- 2026-12-04: Revised the 42-candidate lineage view to sort all leaves globally by held-out bits/trial, place rank 1 at the top, add sparse rank labels, and retain the identical row order for BIC. The black winning path remains explicit; canonical Figure 5 remains unchanged.
- 2026-12-04: Author rejected both “core factorial” and the proposed “evidence-accumulation variants” label because all candidates are evidence-accumulation models. Revised the lineage taxonomy to reuse the original 42-model chart's six input/model-construction groups; decision dynamics form the next branch level. Internal model IDs remain unchanged.
- 2026-12-04: Global leaf sorting made the scientifically correct six-branch lineage overlap. Replaced it with hierarchical performance ordering (families by best descendant, dynamics by best descendant, then leaves), retaining the overall winner at the top and a common row order for bits/trial and BIC.
- 2026-12-04: Author clarified that the final lineage must be strictly sorted. Restored global held-out-bits ordering for all 42 leaves, removed repeated subfamily text, packed the six direct family labels to avoid overlap, and added sparse rank markers; BIC retains the held-out row order.
- 2026-12-03: At the author's request, restored the canonical Figure 5 notebook to the complete 22/42-candidate displays. The compact top-candidate visualization is preserved only as an exploratory alternative in `notebooks/paper_figures/figure05_model_comparison_alternatives.ipynb`, with a separate export directory, until the design is finalized.
- 2026-12-01: Figure 5 migrated from embedded plotting scripts plus cropped canvases to four notebook-native standalone panels (5A-A, 5A-B, 5B-A, 5B-B), followed by separately assembled 5A pulse-only and 5B all-trial composites. The notebook reads the canonical score tables, recomputes displayed rankings, and directly exports editable SVG plus 600-dpi PNG without fitting or rescoring models.
- 2026-11-30: Figures 3 and 4 migrated to the standalone-panels-first architecture and executed end-to-end with the project interpreter. Figure 3 now recomputes conditional-accuracy bins from its accepted trial-level table and directly plots versioned scores, ACC-ME predictions and recovery counts; both LL/BIC and bits/BIC alternatives remain. Figure 4 directly plots finalized A–D estimate tables, including paired mouse parameters and the saved exponential overlay. Neither notebook imports completed artwork or crops a composite. Figures 5–7 remain explicitly pending.
- 2026-11-30: Author clarified that Figure 2 is the structural template and Figures 3 onward must not revert to imported completed figures, screenshots, or crops. Migration order is now explicit: compute/draw/export each standalone panel first, then construct the composite in the final notebook cells. Work resumes with the currently open Figure 3 notebook before Figures 4–7.
- 2026-11-30: Nomenclature standardization completed and validated. Active figures/manuscript sources use ACC-ME, RF-ME, ED-ME, ACC-Coh and ED-Coh through `scripts/paper/model_labels.py`; four regression tests pass, all seven notebook code-cell sets compile, paper scripts compile, and fresh Figure 2/3 previews were inspected. Figure 3's archived-raster relabeler was corrected for right-aligned tick labels and ACC-ME title/legend text. Historical artifacts and internal keys remain unchanged.
- 2026-11-30: Author requested the Figure 2 abbreviations be changed everywhere in the repository. Scope is all active user-facing figure notebooks/scripts and current manuscript text. Internal analysis IDs (`C`, `E`, `ES`, `DDMx`, `ESx`), saved-fit keys, filenames, and historical artifacts remain unchanged for reproducibility and are translated only at the presentation boundary.
- 2026-11-30: Figure 2B review: combined legacy Model and Decision-rule columns into one model-title column. Replaced C/E/ES/DDMx/ESx display labels with ACC-ME, RF-ME, ED-ME, ACC-Coh and ED-Coh; abbreviation definitions are printed in the standalone panel and full figure.
- 2026-11-30: Figure 2 migrated to the accepted notebook-native architecture. The notebook constructs the seeded illustrative evidence, computes the three decision-rule signals, draws standalone A/B figures, exports them directly, and assembles the full figure without importing or cropping `figure2_models.py`.
- 2026-11-30: Author rejected crop-based panel exports and high-level plotting imports. Figure notebooks must be the plotting source of truth: inline transformations/panel code, standalone Figure/Axes per subfigure, direct PNG/SVG export, then optional full-figure assembly. Added step 0c; prior step 0b remains historical infrastructure, not the accepted workflow.
- 2026-11-30: Figure 1B review: author requested one combined pulse timeline rather than separate UCLA/UW rows. Canonical filtered support is Early N=10, Middle N=10, Late N=6 mice; these counts are now displayed above the corresponding blocks.
- 2026-11-30: Author still saw the old Figure 1A because the open IDE notebook retained its earlier in-memory cells and only `manual_v1` exports existed. Figure 1 setup now explicitly reloads `fig1_task_behaviour`, and `draw_A` dereferences the live module function to prevent stale imported-function reuse.
- 2026-11-30: Author rejected manual `RUN_TAG` editing after a rerun raised `FileExistsError`. Export workflow revised: full renders allocate the next `run_vNNN` directory and individual panel cells allocate the next panel `vNNN` stem automatically, preserving prior files without making notebook reruns fail.
- 2026-11-30: Figure 1A review resumed. Author requested the water ports in front of the mice; schematic geometry revised so the mouse faces the display and both lick-port tips lie immediately anterior to the snout, between mouse and display.
- 2026-11-28: Author requested a clean branch and sequential figure review under the approved framework; branch created and Figure 1 review started.
- 2026-11-28: Author requested an editable notebook for every figure. Adopted one notebook per main figure, with variants grouped in Figures 5–7; notebooks expose normalized panel rectangles and export only to a separate manual-output directory. Figure 1 notebook added as the template.
- 2026-11-28: Author rejected exported panel CSVs as notebook inputs because they can become stale. Notebook standard revised: recompute from canonical processed data or call versioned analysis loaders; exported panel CSVs are provenance outputs only. Figure 1 refactored accordingly.
- 2026-11-28: Existing author notebooks/config inspected. Standardized new figure notebooks on `dir_config`, IPython autoreload, direct analysis/helper cells, and one notebook per numbered figure. Figures 5–7 keep selectable alternatives within a single notebook; notebooks are created during review to avoid freezing obsolete panel definitions.
- 2026-11-28: Author requested all notebooks now rather than creating them sequentially. Scope changed to generate Figures 2–7 from the current plotting sources, keep variants inside Figures 5–7, and validate them without rerunning expensive fits.
- 2026-11-28: Notebook suite complete and execution-validated. Figures 5–7 retain alternatives inside one notebook; all manual exports use non-overwriting revision tags. Next step returns to Figure 1 panel review.
- 2026-11-28: Author requested one save cell per subfigure. Added a notebook-infrastructure step before resuming panel review; individual panel revisions must be independently tagged and must not overwrite prior exports.
- 2026-11-28: Added and visually validated 28 independent panel export cells. Twenty-four live Matplotlib panels render directly at 600 dpi with editable-text SVG; four Figure 3 panels copy native SVG/PNG pairs without resampling. Unrelated axes/legends are temporarily hidden for clean composite-panel exports and restored afterward.
