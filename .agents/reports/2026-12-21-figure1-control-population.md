# Report: Figure 1 exact model-control population
Date: 2026-12-21   Agent: Codex   Commit: 0679655 (uncommitted worktree)
Plan: plans/2026-12-21-figure1-control-population.md

## Question
Regenerate the Figure 1 control psychometric sigmoid and response-time panel with the correct 14,014 no-pulse trials used by the original decision-model inputs.

## Summary
Figure 1C–D now select controls by exact `agg_code` membership in the original DDM input archive and validate archived choice and RT values before plotting. The regenerated non-overwriting revision is `notebook_exports/figure01/full_figure/run_v003/` and reports 14,014 controls from 10 mice. One broader descriptive control, `PSUIM7_14_1_344`, is excluded because its pulse-duration metadata are missing. The corrected artwork is byte-identical to `run_v002`, which had already used 14,014 controls; `run_v001` is the earlier 14,015-trial version.

## Findings
- VERIFIED: `/mnt/data/processed/ddm/ddm_inputs_global.npz` contains 14,014 unique responded scheduled-control `agg_code` values, all found in `load_trials()` with identical choice and RT arrays. The broader responded scheduled-control table has 14,015 rows. Source: assertions in `notebooks/paper_figures/figure01_task_behavior.ipynb`, executed 2026-12-21.
- VERIFIED: the sole excluded record is `PSUIM7_14_1_344` (left choice, signed coherence -100%, RT 0.3004732132 s), whose missing pulse-duration metadata excluded it from the original DDM input builder. Source: notebook assertion and `reports/2026-11-18-figure3B-control-fits.md`.
- VERIFIED: removing that record changes the PSUIM7 four-parameter logistic values from `mean=-0.59250294, var=0.04722710, lapse_rate=0.16570876, guess_rate=0.10460744` to `mean=-0.57385455, var=0.04725491, lapse_rate=0.16600887, guess_rate=0.10463535`. The equal-mouse group fit changes from `mean=0.58133368` to `0.58383199`; other group-parameter changes are at most 0.000035. Source: diff of `run_v001` and `run_v003` `fig1_C_psychometric_parameters.csv`.
- VERIFIED: the displayed -100% left-choice RT cell changes from 1,936 to 1,935 eligible trials and its equal-mouse mean from 1.48309974 s to 1.48328533 s. Source: diff of `run_v001` and `run_v003` `fig1_D_rt_group.csv`.
- VERIFIED: `run_v003/source_data/fig1_population.csv` records 14,015 broader descriptive controls, 14,014 plotted/model controls, and one exclusion. PNG, PDF, and SVG exports are present. The `run_v002` and `run_v003` PNG SHA-256 values are both `c3f625963423a0a885be07ec4e461c45c6458a6e09db43058dbd10803a450253`; both use 14,014 trials.
- VERIFIED: visual inspection of `run_v003/figure01.png` found the A–D layout, labels, legend, curves, points, and uncertainty bands intact with no new clipping or overlap.
- VERIFIED: publication-facing editable SVGs are collected in `notebook_exports/selected_figures_pdf_layout/editable_panel_svg_sets/set_v009/`. The set contains all 21 expected SVGs; Figure 1 A–D point to newly generated `v013` standalone sources using 14,014 controls, while Figures 2–6 are preserved from `set_v008`. Source: `set_v009/manifest.json` and file/count/hash checks on 2026-12-21.

## What didn't work
- The registered Jupyter `python3` kernelspec resolves to the system Python 3.10 environment, where pandas and NumPy are binary-incompatible (`numpy.dtype size changed`). No packages were changed. Execution succeeded with a temporary `/tmp` kernelspec pointing to `/src/.venv/bin/python`, following the repository's prior notebook-validation workflow.

## How to reproduce
```bash
.venv/bin/python -m ipykernel install \
  --prefix /tmp/codex-figure1-kernel-20261221 \
  --name figure1-project-venv \
  --display-name "Python 3 (Figure 1 project venv)"

JUPYTER_PATH=/tmp/codex-figure1-kernel-20261221/share/jupyter \
  .venv/bin/jupyter nbconvert --to notebook --execute --inplace \
  notebooks/paper_figures/figure01_task_behavior.ipynb \
  --ExecutePreprocessor.kernel_name=figure1-project-venv \
  --ExecutePreprocessor.timeout=600
```
Inputs: `/mnt/data/processed/ddm/ddm_inputs_global.npz` and canonical tables loaded by `scripts.paper.style.load_trials`. Output: `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/figure01/full_figure/run_v003/`.

## Caveats
The logistic curves are descriptive four-parameter fits, not DDM predictions. Individual fits retain trial-count weighting, while the group curve is an unweighted fit to mouse-level proportions. The numerical correction is necessarily tiny because it removes one of 14,015 descriptive controls.

## Open questions and next steps
- [ ] Commit the notebook, manuscript text, report, and new non-overwriting export if the author wants this revision checkpointed.
- [x] Regenerate the selected-layout Figure 1 standalone SVGs and collect them with the unchanged Figure 2–6 SVGs in non-overwriting `set_v009`.

## Visualization references
- Kassis et al. (2026), *Matplotlib: A scientific visualization library for Python*, arXiv:2609.00065, DOI: 10.48550/arXiv.2609.00065.
