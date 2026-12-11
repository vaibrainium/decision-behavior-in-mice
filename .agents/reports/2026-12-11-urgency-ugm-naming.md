# Report: Urgency and UGM presentation decision
Date: 2026-12-11   Agent: Codex   Commit: commit containing this report (base `52e32c7`)
Plan: plans/2026-11-28-figure-by-figure-review.md

## Question

How should ordinary urgency and the urgency-gating-model (UGM) candidates be distinguished in figures and manuscript prose without presenting overlapping parameterizations as fundamentally different decision mechanisms?

## Summary

AUTHOR DECISION: Treat urgency as a time-dependent gain that can accompany an accumulator, and treat UGM as a constrained short-memory leak-plus-urgency variant rather than a separate decision rule. Candidate labels must still distinguish their fitted parameterizations because leak bounds, urgency bounds, gain bounds, and normalization change predictions and model scores. Figure 5A and the Methods require a coordinated terminology revision; no artwork or manuscript text was changed in this recording step.

## Findings

- VERIFIED: Both implementations use the same readout form, `starting_point + (evidence - starting_point) * (1 + u*t)`, before bound crossing. Source: `src/ddm/simulator.py`, lines 75–90 and 390–398.
- VERIFIED: The ordinary urgency parameter permits `u` from −0.15 to 2 s⁻¹ and ordinary leak from 0 to 5 s⁻¹. Source: `scripts/ddm/fit_mouse_ddm.py`, lines 91–96.
- VERIFIED: The UGM flag requires both leak and urgency, uses leak 2–20 s⁻¹, urgency 0–50 s⁻¹, drift gain up to 50, and normalizes urgency at a 1-s reference by equivalent bound scaling. Source: `scripts/ddm/fit_mouse_ddm.py`, lines 124–132 and 161–176; `src/ddm/simulator.py`, lines 104–114.
- AUTHOR DECISION: Use the presentation labels **Accumulator with urgency**, **Leaky accumulator with urgency**, and **Short-memory leaky accumulator with urgency (UGM variant)**.
- AUTHOR DECISION: Figure 5A should state: “Candidate decision rules include accumulation, leaky accumulation, extrema detection, and sampling. Accumulation models may additionally include a time-dependent urgency gain; UGM variants constrain the evidence state to have a short memory.”
- AUTHOR DECISION: The diagram should distinguish decision rule, leak, and urgency gain rather than list “urgency gating” as a separate mechanism.

## What didn't work

- Treating “urgency” and “urgency gating” as parallel decision-mechanism categories obscures that the UGM candidates reuse the urgency readout while imposing a stronger-leak region and normalization.

## How to reproduce

```bash
cd /src
nl -ba scripts/ddm/fit_mouse_ddm.py | sed -n '91,176p'
nl -ba src/ddm/simulator.py | sed -n '75,114p;390,398p'
```

## Caveats

The normalization is not the only difference between the fitted candidates; their constrained parameter ranges affect predictions and scores. Therefore, collapsing their candidate names would also be misleading. This decision concerns presentation and interpretation, not refitting or merging models.

## Open questions and next steps

- [ ] Revise Figure 5A's model architecture and terminology.
- [ ] Update Figure 5 caption and Methods with the constrained UGM parameter ranges and 1-s normalization.
- [ ] Search active figure/manuscript surfaces for language that presents UGM as an independent decision rule, while preserving internal model IDs and historical provenance.
