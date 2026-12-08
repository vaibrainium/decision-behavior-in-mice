# Editable paper-figure notebooks

These notebooks reconstruct the manuscript figures from canonical processed data and versioned analysis outputs. Exported panel CSVs are outputs for provenance, never figure inputs. They are intended for manual layout and styling changes, not for silently changing statistical analyses.

## Accepted notebook architecture

`figure01_task_behavior.ipynb` through `figure05_model_comparison.ipynb` now use the accepted notebook-native pattern. Each notebook contains the displayed transformations and panel drawing code. Each panel creates its own standalone Matplotlib `Figure`/`Axes` and exports that canvas directly to SVG and 600-dpi PNG. The complete figure is assembled only afterward from the notebook-defined panel functions. A cropped rectangle from a full figure is **not** an accepted subfigure export.

Figures 6–7 predate this decision and still contain generated/script-snapshot or crop-based scaffolding. Treat those notebooks as migration inputs, not final editable sources. Each must be converted to the Figure 1–5 pattern during sequential figure review before its individual-panel workflow is accepted.

They follow the existing repository notebook conventions: paths come from `config.dir_config`, autoreload is enabled when running under IPython, and analysis/helper cells precede layout and plotting cells.

- Edit the panel-size/layout settings near the top of each notebook to move or resize panels.
- Plotting code is kept in panel-specific functions so labels, legends and styles can be changed interactively.
- Exports go to a separate `notebook_exports/` directory and do not overwrite approved figure artifacts.
- Notebooks are freely rerunnable: every full render automatically creates the next `run_vNNN` directory.
- In the accepted Figure 1–4 pattern, every labeled subfigure has its own native plotting section and direct export cell before the final composite section. Run that export repeatedly to create `v001`, `v002`, and later revisions automatically; no manual tag editing is required.
- Standalone Matplotlib panels are rendered directly at 600 dpi for PNG; SVG artists remain vector and text uses `svg.fonttype='none'`.
- Each notebook exposes its canonical inputs, filtering and denominator assertions before plotting.
- Where a panel depends on an expensive fitted model or bootstrap, the notebook calls the versioned analysis loader rather than treating an exported plotting CSV as primary data.

Available notebooks:

1. `figure01_task_behavior.ipynb`
2. `figure02_control_models.ipynb`
3. `figure03_control_results.ipynb`
4. `figure04_pulse_effects.ipynb`
5. `figure05_model_comparison.ipynb` (pulse-only and all-trial variants)
6. `figure06_model_fits.ipynb` (all-trial and pulse-only variants)
7. `figure07_predictive_checks.ipynb` (7A and 7B variants)

The canonical set has exactly one notebook per numbered main figure; alternative versions are selected inside that figure's notebook. Temporary design experiments may live beside it without replacing the canonical source. `figure05_model_comparison_alternatives.ipynb` currently preserves the compact top-candidate Panel B experiment, the pulse-only factorial matrix, an all-trial fitted-`sᵥ` heatmap, a grouped companion panel for the 23 remaining all-trial variants, a compact family-level comparison, and a 42-candidate model-lineage view organized by the original chart's input/model-construction groups and strictly ranked by held-out bits/trial; it exports only to `notebook_exports/figure05_alternatives/`. Figure 1 recomputes its behavioral summaries directly, and Figure 2 constructs its seeded pedagogical signals and model table directly. Figures 3–7 use canonical processed data or explicitly versioned fit, simulation, bootstrap, and analysis artifacts. They never use notebook-exported panel tables as inputs.

`scripts/paper/create_figure_notebooks.py` generated the Figure 2–7 starting points. It refuses to overwrite notebooks unless `--force` is supplied, because later manual edits take priority over regeneration.

Design playgrounds do not replace the canonical numbered notebooks. `figure06_two_column_playground.ipynb` compares control trials with a timing-collapsed pulse column for both the all-trial and pulse-only winners. It combines early, middle, and late conditions within mouse using observed trial-count weights, then computes between-mouse means and SEM. For each winner, data preparation and all four subplots—control choice, pulse choice, control RT, and pulse RT—occupy separate notebook cells and produce independent SVG/PNG exports before the data-redrawn composite; the composite never loads or crops the subplot exports.

`selected_figures_pdf_layout.ipynb` reconstructs the six unique pages selected in `Figures (1).pdf`. The PDF supplies panel placement only. The notebook copies setup, data preparation, and individual subplot drawing functions from the existing figure notebooks; it does not call their composite functions or import completed figure artwork. Native subplot labels, legends, styles, and plotting parameters are retained. Before each page is assembled, every constituent panel is rendered independently and exported as editable SVG plus 600-dpi PNG. Its final collection cell copies the 20 scientific panels and Figure 6's shared legend from that exact notebook run into one non-overwriting folder, `notebook_exports/selected_figures_pdf_layout/editable_panel_svg_sets/set_vNNN/`, with stable `figureNN_Panel.svg` filenames and a source manifest; manual edits to an earlier set are therefore never overwritten by a rerun. Figure 1A is generated from its native vector schematic rather than the PDF raster. `scripts/paper/create_selected_figures_pdf_layout_notebook.py` creates the starting notebook and refuses to overwrite it unless `--force` is explicitly supplied, so later manual notebook edits remain authoritative.
