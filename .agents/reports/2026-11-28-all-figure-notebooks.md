# Report: Editable notebooks for all main figures
Date: 2026-11-28   Agent: Codex   Commit: ceb0832
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can every current main figure be placed in one manually editable notebook per numbered figure without making stale plotting exports the primary inputs or rerunning expensive decision-model fits?

## Summary
Yes. Seven notebooks now cover Figures 1–7. Figure 1 recomputes behavioral summaries from canonical processed trial tables; Figures 2–7 contain editable snapshots of the current plotting/assembly code and explicitly identify versioned model-fit, simulation, bootstrap, or analysis dependencies. Figures 5–7 keep their alternatives inside one notebook. All notebooks executed successfully and rendered valid images; no decision model was refit.

## Findings
- VERIFIED: exactly seven figure notebooks exist in `notebooks/paper_figures/`, one per numbered figure. Source: repository tree at commit `ceb0832`.
- VERIFIED: all code cells compile and execute sequentially under `/src/.venv/bin/python`. Figure 1 reported 10 mice, 50 sessions, and 14,015 responded scheduled-control trials. Sources: `figure01_task_behavior.ipynb` and the sequential-cell validation command used on 2026-11-28.
- VERIFIED: Figures 5, 6, and 7 each render both alternatives from one notebook. Figure 6's observed counts retain 10 mice for control/early/middle and 6 mice for late pulse conditions. Source: `figure05_model_comparison.ipynb`, `figure06_model_fits.ipynb`, and `figure07_predictive_checks.ipynb` execution output.
- VERIFIED: rendered PNGs for Figures 2–7 and both alternatives were opened and verified with Pillow. Figure 3 A2 was 3564 x 2290 px; Figure 4 was 2952 x 1948; Figure 5 variants were 2598 x 2421 and 2598 x 3248; Figure 6 variants were 2125 x 1322; Figure 7 variants were 2125 x 826. Validation outputs were moved to `/tmp/codex-figure-notebook-validation-20261128-*` so the notebooks' `manual_v1` tags remain unused.
- VERIFIED: committed notebooks have no stored execution outputs. Figures 2–7 record SHA-256 hashes of the mirrored plotting scripts in notebook metadata, and those hashes matched the repository sources at validation. Source: integrity audit command run before commit `ceb0832`.
- VERIFIED: manual exports use a revision tag and refuse implicit overwrite. Exported panel tables are outputs, not notebook inputs. Source: all seven notebooks and `notebooks/paper_figures/README.md`.

## What didn't work
- The first Figure 3 validation treated `{DISPLAY_ALTERNATIVE}` literally in the preview filename. The generator now formats the selection at runtime.
- Figure 3's Pillow `Image` import shadowed IPython's preview class. The setup now aliases it as `IPythonImage`, preventing plotting-source namespace collisions.
- The repository virtual environment does not include `nbformat`/`nbclient`, so no package was installed. Validation executed notebook code cells sequentially in isolated Python processes using the repository environment.

## How to reproduce
Open any notebook in `notebooks/paper_figures/` with the repository kernel and run all cells. Change `RUN_TAG` for every new export. Figures 5–7 expose `RUN_VARIANTS` dictionaries. The Figure 2–7 starting notebooks can be regenerated only before manual editing with:

```bash
.venv/bin/python -m scripts.paper.create_figure_notebooks
```

The generator refuses to replace existing notebooks unless `--force` is explicitly supplied.

## Caveats
- Figure 3 is currently an editable composition of versioned panel artifacts, not a single direct-data analysis notebook. Component code can be brought inline as each panel is reviewed.
- Figures 4–7 necessarily depend on versioned fitted-model, simulation, bootstrap, or analysis products; the notebooks verify and plot these products but do not recreate expensive fits.
- The embedded plotting-source snapshots can diverge from later script edits. Notebook metadata records the source hash at creation; manual notebook edits should not be overwritten by regeneration.

## Open questions and next steps
- [ ] Resume Figure 1 panel review using `figure01_task_behavior.ipynb`.
- [ ] During each panel review, decide whether any assembly/artifact dependency should be replaced by direct analysis code.
- [ ] Use a new `RUN_TAG` for every author revision.
