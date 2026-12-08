# Report: PDF-layout notebook from individual subplot code
Date: 2026-12-06   Agent: Codex   Commit: `6a79c95`
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can the figure selection in `Figures (1).pdf` be reproduced without importing or calling any existing composite figure?

## Summary
VERIFIED: `notebooks/paper_figures/selected_figures_pdf_layout.ipynb` reconstructs the PDF's six unique pages from individual subplot setup, data, and drawing code copied from the existing notebooks. The PDF is used only for page placement, except for the Figure 1 page's task-illustration raster; the separately exported Figure 1A panel uses the native vector schematic. No source composite function, rendered complete figure, or shared restyling layer is used. All 43 code cells execute with the project interpreter, each page exports editable SVG plus 600-dpi PNG, and all constituent panels export independently.

## Findings
- VERIFIED: Pages 1 and 2 of the seven-page PDF are duplicates, yielding six unique figure layouts. PDF SHA256: `b3163be5e4f0d3d0117ce9f68adc52ac2fba7fb3fbbe3571b322668b9bb1860a`. Source: notebook provenance cell and `Figures (1).pdf`.
- VERIFIED: Static search of the generated notebook finds no `make_figure*`, `draw_composite`, `selected_figures_harmonized`, `PUBLICATION_STYLE`, or `harmonize_figure` references. Source: `rg` command below.
- VERIFIED: All 43 code cells executed sequentially with `/src/.venv/bin/python`; source summaries and assertions completed, producing six page SVG/PNG pairs and 21 standalone panel/legend SVG/PNG pairs under `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/selected_figures_pdf_layout/`.
- VERIFIED: PNG exports are 4251 x 2391 pixels at approximately 600 dpi. SVG export uses `svg.fonttype='none'` so labels remain editable text. Source: export helper in the notebook and Pillow metadata check.
- VERIFIED: Figure 1's task illustration is the sole PDF-derived raster asset: `notebooks/paper_figures/assets/figure01_task_illustration_from_figures1_pdf.png`. All scientific plots are drawn from source notebook code.
- VERIFIED: Each constituent panel is rendered as its own native Matplotlib figure before page assembly. The final notebook cell copies the exact 20 panel SVG paths plus Figure 6's shared legend into one non-overwriting collection. After applying the requested plot typography across Figures 1–6 (9-pt ticks, 10-pt axis labels, plot notes at least 9 pt), all 43 cells executed and produced `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/selected_figures_pdf_layout/editable_panel_svg_sets/set_v003/`. All 21 SVGs retain editable text; figure-level schematic prose is deliberately exempt from the quantitative-panel font rule to preserve layout.

## What didn't work
- The first implementation (`selected_figures_harmonized.ipynb`) was rejected because it introduced a common restyling layer and treated existing composites as sources. It was superseded rather than retained as an alternative.
- The first SVG collection gathered six assembled page files. The author clarified that individual panels were required; that generated page-level collection was removed and replaced by the verified 21-file panel collection.
- The registered/system Jupyter kernel resolves to an incompatible Python 3.10 NumPy/Matplotlib stack. Validation therefore executed notebook code cells sequentially with the existing project Python 3.12 environment; no packages or kernelspecs were changed.

## How to reproduce
From `/src`, create the starting notebook only when it does not already exist:

```bash
.venv/bin/python scripts/paper/create_selected_figures_pdf_layout_notebook.py
```

Then open `notebooks/paper_figures/selected_figures_pdf_layout.ipynb` with the project kernel and run all cells. Validation used:

```bash
MPLBACKEND=Agg .venv/bin/python -c "import json; from pathlib import Path; p=Path('notebooks/paper_figures/selected_figures_pdf_layout.ipynb'); nb=json.loads(p.read_text()); ns={'__name__':'__notebook_validation__'}; cells=[c for c in nb['cells'] if c['cell_type']=='code']; [(exec(compile(''.join(c['source']),f'{p}:cell-{i+1}','exec'),ns)) for i,c in enumerate(cells)]; print(len(cells))"
rg -n "make_figure[1-7]|draw_composite|selected_figures_harmonized|PUBLICATION_STYLE|harmonize_figure" notebooks/paper_figures/selected_figures_pdf_layout.ipynb
git diff --check
```

## Caveats
- Figure 1's task illustration remains raster artwork inherited from the supplied PDF.
- The source PDF is user-supplied and remains untracked pending an explicit decision about committing it.
- The notebook generator is a bootstrap tool. After manual edits, the notebook is authoritative and should not be overwritten with `--force`.

## Open questions and next steps
- [ ] Author fine-tunes page placement and chooses final Figure 5 presentation.
- [ ] Continue sequential figure, caption, Results, and Methods review.
