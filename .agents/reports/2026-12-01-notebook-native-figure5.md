# Report: Notebook-native Figure 5
Date: 2026-12-01   Agent: Codex   Commit: `bd91c18` (canonical notebook); `73ba5c0` (exploratory alternatives)
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question
Can Figure 5 be made genuinely notebook-native, with editable standalone panels generated from score tables rather than embedded scripts, screenshots, or crops?

## Summary
Figure 5 now contains four independent panel sections: conceptual and score-comparison panels for the pulse-only 5A variant and the all-trial 5B variant. Each panel is drawn directly with Matplotlib and exported to SVG and 600-dpi PNG before either composite is assembled. All notebook cells execute successfully without refitting or rescoring decision models.

## Findings
- VERIFIED: 5A reads 22 pulse-only candidates across 10 mice and 11,479 held-out trial assignments. Held-out bits/trial favors `pulse_norm_ugm_no_sv`; BIC favors `pulse_linear_leak`. Source: `pulse_only_bits_2026-11-18/bits_summary.csv`; notebook load/verification and panel cells.
- VERIFIED: 5B reads 42 joint control-plus-pulse candidates across 10 mice and 25,493 held-out trial assignments. Both held-out bits/trial and BIC favor `power_leak_urgency`. Source: `model_ic_summary_2026-11-12_rescored.csv` and `model_ic_per_mouse_2026-11-12_rescored.csv`; notebook load/verification and panel cells.
- VERIFIED: no `imshow`, crop, embedded plotting source, subprocess, or `runpy` pattern remains in `notebooks/paper_figures/figure05_model_comparison.ipynb`.
- VERIFIED: the canonical notebook retains the complete 22- and 42-candidate Panel B displays. A compact union-of-top-five-under-each-criterion experiment is isolated in `notebooks/paper_figures/figure05_model_comparison_alternatives.ipynb` and is not part of the canonical figure pending author selection.

## What didn't work
- The first composite render placed Panel B's figure-level label over Panel A's title. The shared drawing function now accepts an explicit label position, and composite headings are offset from their panel letters.

## How to reproduce
Run all cells in `notebooks/paper_figures/figure05_model_comparison.ipynb` using the project `.venv` with a noninteractive Matplotlib backend. Outputs are versioned under `dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/figure05/`.

## Caveats
The notebook visualizes existing canonical score tables; it does not rerun fits or rescore trials. Candidate coverage is not a balanced factorial design, as explicitly stated in both conceptual panels.

## Open questions and next steps
- [ ] Review/select whether 5A or 5B belongs in the main paper.
- [ ] Migrate Figures 6 and 7 to the same notebook-native architecture.
