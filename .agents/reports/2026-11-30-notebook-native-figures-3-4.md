# Report: Notebook-native Figures 3 and 4
Date: 2026-11-30   Agent: Codex   Commit: `bd91c18`
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can Figures 3 onward be edited panel-by-panel inside their notebooks, with standalone panels generated before the composite and without completed-image imports or crops?

## Summary
Figures 3 and 4 were migrated to the accepted notebook-native architecture. Each notebook loads canonical/versioned analysis outputs, verifies support, defines panel-level drawing functions, renders and directly exports each standalone canvas, then assembles the composite in the final cells. No decision-model fits, bootstraps, selections, or tests were rerun. Figure 2 was reordered so its already-native standalone panels precede its composite.

## Findings
- VERIFIED: `notebooks/paper_figures/figure03_control_results.ipynb` executes all code cells with `.venv/bin/python`; it verifies 14,014 control trials from 10 mice, five candidates, and recovery row totals of 20. Direct outputs: `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/figure03/`. Command: direct sequential execution of every code cell with `MPLBACKEND=Agg .venv/bin/python`.
- VERIFIED: Figure 3 retains both LL/BIC and bits/BIC model-comparison alternatives; ACC-ME psychometric predictions are saved model points joined at tested coherences, with no logistic display fit. Source paths and hashes are written by the final notebook cell.
- VERIFIED: `notebooks/paper_figures/figure04_pulse_effects.ipynb` executes all code cells with `.venv/bin/python`; it verifies 10 mice for paired fits, six late-pulse mice, six latency bins, and 600 saved bootstrap fits. Direct outputs: `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/figure04/`.
- VERIFIED: Neither migrated notebook calls `export_panel`, imports a completed PNG/SVG, or crops a composite. Standalone SVG/600-dpi PNG exports are created with `Figure.savefig` before the composite section.

## What didn't work
- `jupyter nbconvert --execute` selected the stale system Python 3.10 kernel, whose Matplotlib extension was compiled against NumPy 1.x while NumPy 2.2.6 was loaded. This is an environment/kernel-registration problem, not a notebook-code failure. Validation therefore used direct sequential execution with the repository `.venv` interpreter; no package changes were made.

## How to reproduce
Open either notebook with the repository `.venv` kernel and run top-to-bottom. For headless validation, read the notebook JSON and `exec(compile(...))` each code cell sequentially with `MPLBACKEND=Agg .venv/bin/python`. The final cells create new non-overwriting `run_vNNN` composite directories and `vNNN` standalone panel revisions.

## Caveats
Figures 5–7 still use the rejected snapshot/crop scaffolding and are not yet accepted as notebook-native. Figure 3/4 layouts remain editable review layouts rather than a claim of final journal compliance.

## Open questions and next steps
- [ ] Migrate Figure 5 variants to native conceptual/comparison panels and composite-last order.
- [ ] Migrate Figure 6 variants to native psychometric/RT panels and composite-last order.
- [ ] Migrate Figure 7 variants to native predictive-check panels and composite-last order.
