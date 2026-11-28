# Editable paper-figure notebooks

These notebooks reconstruct the manuscript figures from canonical processed data and versioned analysis outputs. Exported panel CSVs are outputs for provenance, never figure inputs. They are intended for manual layout and styling changes, not for silently changing statistical analyses.

They follow the existing repository notebook conventions: paths come from `config.dir_config`, autoreload is enabled when running under IPython, and analysis/helper cells precede layout and plotting cells.

- Edit `FIGSIZE` and `PANELS` near the top of each notebook to move or resize panels.
- Plotting code is kept in panel-specific functions so labels, legends and styles can be changed interactively.
- Exports go to a separate `notebook_exports/` directory and do not overwrite approved figure artifacts.
- Every labeled subfigure has its own export cell. Change that cell's panel-revision tag, then run only that cell to write an editable-text SVG and PNG without rerendering other panels.
- Live Matplotlib panels are rendered directly at 600 dpi for PNG; SVG artists remain vector and text uses `svg.fonttype='none'`. Figure 3 currently copies each native panel SVG and native-resolution PNG (240–300 dpi metadata, at least 1176 px wide) without resampling because it is an assembly notebook.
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

There is exactly one notebook per numbered main figure; alternative versions are selected inside that figure's notebook. Figure 1 recomputes its behavioral summaries directly. Figures 2–7 contain editable snapshots of the current plotting/assembly scripts and use canonical processed data or explicitly versioned fit, simulation, bootstrap, and analysis artifacts. They never use notebook-exported panel tables as inputs.

`scripts/paper/create_figure_notebooks.py` generated the Figure 2–7 starting points. It refuses to overwrite notebooks unless `--force` is supplied, because later manual edits take priority over regeneration.
