# Plan: Figure captions and Methods draft
Status: done
Created: 2026-12-08 by Codex
Related reports: reports/2026-12-08-figure-captions-methods-draft.md

## Goal
Produce publication-ready draft captions for every figure in `Figures draft.pdf` and a Methods draft whose factual and numerical statements are traceable to repository code, reports, and existing manuscript sources.

## Context
The supplied PDF is the author's current paper-figure selection. Figures 1–6 have notebook-native sources and provenance reports under `.agents/reports/`; current analysis language must preserve the distinction between descriptive behavioral fits, direct DDM predictions, pulse timing evidence, and model limitations.

## Assumptions
- `Figures draft.pdf` defines the figures and panel order for this draft.
- Neuron is the intended journal, but this pass prioritizes scientifically complete prose over final journal production formatting.
- No unverified animal-protocol, apparatus, software-version, or approval detail will be invented; unresolved details will be marked explicitly.

## Steps
- [x] 1. Inventory every PDF page/panel and map it to its notebook/script and current analysis artifact.
- [x] 2. Reconcile sample sizes, filters, estimands, uncertainty, model-fit domains, and statistical tests from code/reports.
- [x] 3. Draft complete figure captions in panel order, defining symbols, lines, uncertainty, N, and analysis scope.
- [x] 4. Draft Methods sections covering animals/task, preprocessing and exclusions, behavioral summaries, control-model comparison, pulse analyses, DDM fitting/comparison, predictions, and statistics.
- [x] 5. Verify the draft against figure sources and record all unresolved author-supplied details as explicit placeholders.
- [x] 6. Save the draft and a provenance report; update `.agents/STATUS.md`.

## Out of scope
- Introduction, Results, Discussion, references, declarations, ethics wording, and final Neuron submission formatting.
- New model fits, simulations, statistical tests, or changes to figure artwork.

## Log
- 2026-12-08: Started from the author's current figure PDF; local `pdfinfo`/`pdftotext` are unavailable, so PDF inventory will use an installed local Python library without installing packages.
- 2026-12-08: The PDF contains seven pages but six unique numbered figures; pages 1 and 2 are alternate Figure 1 layouts. The draft will provide one Figure 1 caption and flag the duplicate for author resolution.
- 2026-12-08: Verified Figure 5 bits/trial as `-heldout_nll/(n_heldout ln 2)` within mouse, averaged equally across 10 mice; this is not the separate fixed-bin information-gain score.
- 2026-12-08: Verified Figure 6 as a full-fit descriptive overlay for `power_leak_urgency`, not held-out validation.
- 2026-12-08: Author replaced the source PDF with `Figures draft.pdf` (SHA-256 `0785b3936b21aa13c22b92da7a648b48de55de32150a19308b4eb0403b444b23`). It contains six unique pages, eliminating the duplicate Figure 1 variant; Figure 6 is explicitly lettered A–D.
- 2026-12-08: Captions and Methods draft completed and checked with `git diff --check`; no fits, statistics, or figure artwork changed.
