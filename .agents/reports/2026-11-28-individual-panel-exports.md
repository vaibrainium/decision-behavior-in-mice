# Report: Individual publication-quality panel exports
Date: 2026-11-28   Agent: Codex   Commit: df0b919
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can every subfigure in the seven editable figure notebooks be edited and exported independently as both publication-quality PNG and editable SVG?

## Summary
Yes. The notebooks now contain 28 independent panel-export cells. Twenty-four live Matplotlib panels render directly at 600 dpi and retain SVG text as text; the four Figure 3 assembly panels copy their existing native PNG/SVG artifacts without resampling. Exports are revision-tagged and refuse implicit overwrite.

## Findings
- VERIFIED: Figures 1–7 contain 28 independent export cells: 4, 2, 4, 4, 4, 4, and 6 cells respectively. Source: `notebooks/paper_figures/*.ipynb` and generator `scripts/paper/create_figure_notebooks.py` at commit `df0b919`.
- VERIFIED: all seven notebooks executed sequentially without decision-model refits, and every export cell completed. The audit found 24 directly rendered 600-dpi PNG/SVG pairs and 4 native Figure 3 PNG/SVG pairs. Source: sequential notebook validation run on 2026-11-28.
- VERIFIED: live SVG files retain editable `<text>` elements, all SVG files parse, all PNG files open with Pillow, live PNG metadata exceeds 590 dpi, and every panel PNG is at least 600 x 400 pixels. Source: export audit run on 2026-11-28.
- VERIFIED: panel cropping was visually inspected, including composite-panel isolation in Figures 4, 6, and 7. Unrelated axes and legends are hidden only during export and restored afterward. Source: `scripts/paper/notebook_panel_export.py` and visual review on 2026-11-28.
- VERIFIED: four helper tests pass by direct invocation, covering resolution/vector text, overwrite protection, native artifact copying, and restoration of hidden artists. Source: `tests/test_notebook_panel_export.py`; command below.

## What didn't work
- The repository environment does not contain `pytest`; no package was installed. The four plain test functions were invoked directly with the repository Python environment.
- Initial composite crops included neighboring labels or shared legends. Panel cells now pass explicit axes/artists to hide during export.

## How to reproduce
Open a notebook in `notebooks/paper_figures/`, edit the relevant panel, change that panel cell's `PANEL_*_REVISION` value, and run only that export cell. It writes `.png`, `.svg`, and `.json` files below the current manual run's `panels/` directory.

Helper tests:

```bash
.venv/bin/python -c "import tests.test_notebook_panel_export as t; from pathlib import Path; import tempfile; funcs=[t.test_export_panel_writes_vector_and_direct_600_dpi_raster,t.test_export_panel_refuses_implicit_overwrite,t.test_copy_panel_artifacts_returns_destination_paths,t.test_export_panel_temporarily_hides_and_restores_artists]; [(lambda d,f: f(Path(d)))(tempfile.mkdtemp(),f) for f in funcs]"
```

## Caveats
- Figure 3 remains an assembly notebook. Its four panel cells preserve native PNG/SVG sources; PNG metadata is 240–300 dpi rather than being artificially upsampled. Use the vector SVG for publication, or rebuild those panels directly during Figure 3 review.
- Running the notebook generator with `--force` can replace manual notebook edits; normal use refuses replacement.

## Open questions and next steps
- [ ] Review and edit Figure 1 one panel at a time.
- [ ] Rebuild Figure 3 panels directly when its panel review begins if uniform direct 600-dpi raster exports are required.
