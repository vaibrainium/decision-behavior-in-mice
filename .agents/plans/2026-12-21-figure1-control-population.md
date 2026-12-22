# Plan: Regenerate Figure 1 with the model-control population
Status: done
Created: 2026-12-21 by Codex
Related reports: reports/2026-12-21-figure1-control-population.md

## Goal
Regenerate Figure 1's control psychometric sigmoid and response-time panel from the exact 14,014 responded controls used in Figure 3/model fitting, while preserving the current A-D layout and all earlier exports.

## Context
The current Figure 1 notebook uses 14,015 responded scheduled controls from `load_trials()`. Figure 3's verified DDM input contains 14,014; the sole extra Figure 1 trial is `PSUIM7_14_1_344` (left response, -100% coherence, RT 0.3004732132 s), excluded by the DDM input builder because pulse duration is missing. The current psychometric display uses descriptive four-parameter logistic (`logit_4`) fits, not decision-model predictions.

## Assumptions
- "Correct number" means aligning Figure 1's control-behavior panels with the exact Figure 3/model-control population, not retaining the broader descriptive population.
- Exact membership in `/mnt/data/processed/ddm/ddm_inputs_global.npz` is authoritative; the figure code should filter by `agg_code` rather than reimplement input-builder eligibility rules.
- Individual sigmoid fits retain trial-count weighting; the group sigmoid remains an unweighted descriptive fit to equal-mouse proportions.

## Steps
- [x] 1. Audit the current Figure 1 notebook and reproduce the 14,015 versus 14,014 one-trial difference.
- [x] 2. Update the canonical Figure 1 notebook and duplicated selected-layout Figure 1 source to use exact DDM control IDs and assert 14,014 trials.
- [x] 3. Execute the canonical Figure 1 notebook to a new non-overwriting export directory.
- [x] 4. Verify source counts, fitted-curve inputs/outputs, retained layout, vector/raster exports, and visually inspect the regenerated figure.
- [x] 5. Write a report, update `.agents/STATUS.md`, and provide the new Figure 1 paths.

## Out of scope
Changing the sigmoid family, fitting decision models, altering raw data, changing pulse panels, or overwriting prior Figure 1 exports.

## Log
- 2026-12-21: New focused correction requested while the separate no-pulse leak fits run on Hyak.
- 2026-12-21: Updated the canonical and selected-layout notebook sources to join by the archived DDM `agg_code` values and validate choices/RTs; also corrected the active caption and methods text while retaining the broader 14,015 count as provenance.
- 2026-12-21: Initial `nbconvert` attempt failed before execution because the registered kernel uses binary-incompatible system pandas/NumPy. A temporary kernelspec pointing to the existing project `.venv` completed successfully without package changes.
- 2026-12-21: Exported and visually inspected `full_figure/run_v003`; its 14,014-trial artwork is byte-identical to already-correct `run_v002`, while `run_v001` is the historical 14,015-trial revision.
- 2026-12-21: Follow-up corrected the handoff location: generated selected-layout Figure 1 standalone panels `v013` and created the complete non-overwriting editable collection `editable_panel_svg_sets/set_v009` (21 SVGs). Full selected-layout execution could not start because `/src/Figures (1).pdf` is absent, so Figures 2–6 were preserved byte-for-byte from `set_v008`; the recorded source-PDF hash and typography settings were retained in the manifest.
