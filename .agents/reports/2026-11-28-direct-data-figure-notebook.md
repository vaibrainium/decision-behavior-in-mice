# Report: Direct-data Figure 1 notebook
Date: 2026-11-28   Agent: Codex   Commit: 95b1629 (initial notebook)
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can the editable Figure 1 notebook recompute its panels from canonical processed trials rather than reading potentially stale exported plotting CSVs?

## Summary
Yes. The notebook now loads the canonical responded and censored trial tables, reconstructs scheduled pulse labels, applies the scheduled-control/responded filter, recomputes mouse/group summaries and descriptive psychometric fits, and writes panel CSVs only as outputs. Direct-data summaries match the accepted Figure 1 tables. A lightweight trial-label module removes an accidental OpenCV dependency from behavioral figure loading.

## Findings
- VERIFIED: canonical input has 30,045 eligible records: 25,508 responses and 4,537 without a response by 5 s, across 10 mice and 50 sessions. The Figure 1 scheduled-control population has 14,015 responses. Source: notebook denominator assertions using `/mnt/data/processed/valid_data.csv` and `censored_trials.csv` through `scripts.paper.style.load_trials`.
- VERIFIED: recomputed schedule, psychometric mouse/group, and choice-conditioned RT mouse/group tables match the accepted v6 tables under `pandas.testing.assert_frame_equal` (numeric tolerance 1e-12).
- VERIFIED: the recomputed group four-parameter curve differs from the accepted curve by at most 1.59e-7 probability units, consistent with optimizer numerical tolerance.
- VERIFIED: notebook JSON is valid; all code cells execute in order; PNG/PDF/SVG plus eight derived source tables are produced in the ignored manual-export directory.
- VERIFIED: `scheduled_pulse` moved to `scripts/ddm/trial_labels.py`; a pure-assert unit test covers no-pulse, direction, early/middle/late, and no-change cases. The repository environment lacks pytest, so the test function was invoked directly rather than installing a package.

## What didn't work
- The initial notebook read the accepted panel CSVs. That was useful for layout but could become stale relative to processing code.
- The first direct-data run failed because `load_trials()` imported `scheduled_pulse` from the full motion-energy builder, which transitively imported OpenCV and required unavailable `libGL.so.1`. The label helper itself needs only NumPy, so it was separated.

## How to reproduce
Run all cells in `notebooks/paper_figures/figure01_task_behavior.ipynb` with the repository `.venv` kernel. The notebook asserts the population denominators before plotting and exports to `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/figure01/`.

## Caveats
- Canonical processed trial tables remain derived data; their preprocessing provenance must remain documented separately.
- Later model figures may require expensive fit/simulation products. Their notebooks should call versioned analysis loaders and verify fit metadata, not refit automatically or treat display CSVs as primary evidence.

## Open questions and next steps
- [ ] Apply the direct-data/versioned-loader standard to Figures 2–7 as each is reviewed.
- [ ] Keep exported panel tables as reproducibility outputs only.
