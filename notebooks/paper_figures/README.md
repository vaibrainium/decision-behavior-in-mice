# Editable paper-figure notebooks

These notebooks reconstruct the manuscript figures from canonical processed data and versioned analysis outputs. Exported panel CSVs are outputs for provenance, never figure inputs. They are intended for manual layout and styling changes, not for silently changing statistical analyses.

They follow the existing repository notebook conventions: paths come from `config.dir_config`, autoreload is enabled when running under IPython, and analysis/helper cells precede layout and plotting cells.

- Edit `FIGSIZE` and `PANELS` near the top of each notebook to move or resize panels.
- Plotting code is kept in panel-specific functions so labels, legends and styles can be changed interactively.
- Exports go to a separate `notebook_exports/` directory and do not overwrite approved figure artifacts.
- Each notebook exposes its canonical inputs, filtering and denominator assertions before plotting.
- Where a panel depends on an expensive fitted model or bootstrap, the notebook calls the versioned analysis loader rather than treating an exported plotting CSV as primary data.

Planned notebooks:

1. `figure01_task_behavior.ipynb`
2. `figure02_control_models.ipynb`
3. `figure03_control_results.ipynb`
4. `figure04_pulse_effects.ipynb`
5. `figure05_model_comparison.ipynb` (pulse-only and all-trial variants)
6. `figure06_model_fits.ipynb` (all-trial and pulse-only variants)
7. `figure07_predictive_checks.ipynb` (7A and 7B variants)

The notebooks are added as each figure is reviewed so that they reflect the accepted analysis and panel definitions rather than obsolete drafts. There will be exactly one notebook per numbered main figure; alternative versions are selected inside that figure's notebook.
