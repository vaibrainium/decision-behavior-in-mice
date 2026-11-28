# Editable paper-figure notebooks

These notebooks reconstruct the current manuscript figures from versioned source tables. They are intended for manual layout and styling changes, not for changing statistical analyses.

- Edit `FIGSIZE` and `PANELS` near the top of each notebook to move or resize panels.
- Plotting code is kept in panel-specific functions so labels, legends and styles can be changed interactively.
- Exports go to a separate `notebook_exports/` directory and do not overwrite approved figure artifacts.
- Source tables and the analysis scripts that produced them remain the provenance record.

Planned notebooks:

1. `figure01_task_behavior.ipynb`
2. `figure02_control_models.ipynb`
3. `figure03_control_results.ipynb`
4. `figure04_pulse_effects.ipynb`
5. `figure05_model_comparison.ipynb` (pulse-only and all-trial variants)
6. `figure06_model_fits.ipynb` (all-trial and pulse-only variants)
7. `figure07_predictive_checks.ipynb` (7A and 7B variants)

The notebooks are added as each figure is reviewed so that they reflect the accepted analysis and panel definitions rather than obsolete drafts.
