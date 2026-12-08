# Report: Figure captions and Methods draft for current paper figures
Date: 2026-12-08   Agent: Codex   Commit: `cf2fad9`
Plan: plans/2026-12-08-figure-captions-methods.md

## Question

Produce complete captions and a Methods draft for the author's current paper figures without inventing missing experimental details or conflating descriptive fits, held-out validation, and full-fit model checks.

## Summary

VERIFIED: `Figures draft.pdf` contains six pages corresponding to Figures 1–6. Captions now follow its panel order and define the plotted data, models, uncertainty, sample support, and analysis scope. A new Methods draft covers the task, filtering, descriptive analyses, stimulus reconstruction, decision models, simulation likelihood, cross-validation, recovery, pulse analyses, all-trial model comparison, and direct model predictions. Unrecoverable animal, apparatus, ethics, availability, and software-version details remain explicit author placeholders.

## Findings

- VERIFIED: The source PDF has six pages and SHA-256 `0785b3936b21aa13c22b92da7a648b48de55de32150a19308b4eb0403b444b23`. Source: `/src/Figures draft.pdf`; command: `sha256sum "Figures draft.pdf"`; local text inventory: `/tmp/extract_figure_pdf_text.py`.
- VERIFIED: The caption packet contains six captions aligned to the current panels, including Figure 6A–D. Source: `dissemination/paper_accumulation/draft_2026-11-15/figure_captions_draft_2026-12-08.md`.
- VERIFIED: Figure 5 bits/trial is `-heldout_nll/(n_heldout * ln 2)` within mouse followed by an equal-mouse mean; BIC is based on independently rescored full-data fits. Source: `notebooks/paper_figures/figure05_model_comparison.ipynb`, score-loading cells; `dissemination/figures/qc/model_ic_{summary,per_mouse}_2026-11-12_rescored.csv`.
- VERIFIED: Figure 6 is described as a descriptive full-fit overlay for `power_leak_urgency`, not held-out validation; timing is collapsed within mouse before equal-mouse aggregation. Source: `notebooks/paper_figures/figure06_two_column_playground.ipynb`; `reports/2026-11-25-best-all-trial-model-fit-preview.md`.
- VERIFIED: Methods draft contains no invented author metadata; unresolved details are marked `[AUTHOR TO SUPPLY: ...]`. Source: `dissemination/paper_accumulation/draft_2026-11-15/methods_draft_2026-12-08.md`.
- VERIFIED: The combined editable Word draft is generated locally from the two dated Markdown sources and contains the six captions, Methods, equations, and seven unresolved author placeholders. Source: `scripts/paper/package_captions_methods_2026_12_08.py`; output: `dissemination/paper_accumulation/draft_2026-11-15/figure_captions_and_methods_draft_2026-12-08.docx`.

## What didn't work

- System PDF utilities and Python PDF libraries were unavailable. The PDF text layer was inventoried locally with a small standard-library extractor; no package was installed and no document content was sent externally.
- The prior source PDF named in the initial request had been replaced, so it could not be byte-compared. The new PDF was treated as the source of truth and directly inventoried.

## How to reproduce

```bash
cd /src
sha256sum "Figures draft.pdf"
.venv/bin/python /tmp/extract_figure_pdf_text.py "Figures draft.pdf"
.venv/bin/python scripts/paper/package_captions_methods_2026_12_08.py \
  --output /tmp/figure_captions_and_methods_check.docx
git diff --check -- \
  dissemination/paper_accumulation/draft_2026-11-15/figure_captions_draft_2026-12-08.md \
  dissemination/paper_accumulation/draft_2026-11-15/methods_draft_2026-12-08.md
```

Numerical and methodological provenance was checked against `methods.md`, figure-specific captions, the Figure 5/6 notebooks, and reports cited in the plan log. No model was refit, no statistic was recomputed, and no package was installed.

## Caveats

The draft still requires author-supplied animal, ethics, acquisition-apparatus, data-availability, and frozen software-version information. Formal bibliography entries were not generated in this task. The Methods wording follows the current six figures; later panel or analysis changes require caption and Methods reconciliation.

## Open questions and next steps

- [ ] Author supplies the bracketed experimental and administrative details.
- [ ] Author reviews the proposed figure titles and mechanistic caution language, especially Figures 4–6.
- [ ] Reconcile Results text and formal citations with this caption/Methods version after author approval.
