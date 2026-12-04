# Report: Control-model nomenclature standardized
Date: 2026-11-30   Agent: Codex   Commit: `bd91c18`
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
How should the finalized Figure 2 model abbreviations be applied consistently without invalidating saved fits or provenance?

## Summary
Active presentation sources now use ACC-ME, RF-ME, ED-ME, ACC-Coh and ED-Coh. A central translation module maps the immutable analysis IDs C, E, ES, DDMx and ESx at the display boundary. Current figure notebooks/scripts and top-level Methods, Results and working-draft Markdown were updated; archived artifacts, saved-fit keys and filenames were intentionally retained.

## Findings
- VERIFIED: the canonical map and full titles are defined in `scripts/paper/model_labels.py`; four direct regression tests pass in `tests/test_paper_model_labels.py`. Command: `.venv/bin/python -c "import tests.test_paper_model_labels as t; ..."` run 2026-11-30.
- VERIFIED: all seven `notebooks/paper_figures/figure*.ipynb` code-cell sets compile, and all `scripts/paper/*.py` files compile. Commands: notebook `compile(...)` audit and `.venv/bin/python -m py_compile scripts/paper/*.py tests/test_paper_model_labels.py`, run 2026-11-30.
- VERIFIED: fresh non-overwriting Figure 2, Figure 3A, Figure 3B and recovery previews rendered in `/tmp/model-label-preview-vg3z2M/`. The notebook-native Figure 2 rendered to `/tmp/figure02-notebook-canonical.png`. Figure 3 notebook composition rendered in `/tmp/figure3-notebook-labels-v2-4bOgk6/`; visual inspection confirmed clean ACC-ME/RF-ME/ED-ME/ACC-Coh/ED-Coh labels after fixing right-aligned raster text anchors.
- VERIFIED: active manuscript files `methods.md`, `results.md` and `working_draft_v3.md` contain no DDMx, ESx, “model C,” or “alternative-minus-C” presentation text. Source: `test_active_manuscript_sources_do_not_expose_legacy_labels`.

## What didn't work
- A first Figure 3 preview redrew right-aligned recovery labels with a left anchor, producing old/new overlap. `relabel()` now recognizes SVG `text-anchor: end`; it also translates “Model C” fit-panel title and legend text.
- The first recovery preview command pointed to `figures_v5/`, but the source tables are in `figure3_control_results_2026-11-17/`; the corrected command rendered successfully.

## How to reproduce
```bash
.venv/bin/python -m py_compile scripts/paper/*.py tests/test_paper_model_labels.py
.venv/bin/python -c "import tests.test_paper_model_labels as t; t.test_control_model_display_labels_are_canonical(); t.test_model_titles_and_unknown_ids(); t.test_abbreviation_note_defines_all_tokens(); t.test_active_manuscript_sources_do_not_expose_legacy_labels()"
```

## Caveats
Historical figure exports, evidence snapshots, agent reports, fit directories and serialized model keys retain the legacy identifiers. Renaming those files or stored values would break joins, hashes and reproducibility; active plotting translates them instead. Existing Word packets are versioned historical exports and were not overwritten.

## Open questions and next steps
- [ ] Continue Figure 2 panel review using the notebook-native source.
- [ ] When Figure 3 is rebuilt notebook-native, remove its temporary archived-artifact relabeling path and draw the canonical labels directly.
