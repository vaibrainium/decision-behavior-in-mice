# Report: Comment 7 trial-level RT floor
Date: 2026-12-25   Agent: Codex   Base commit: cefbd42
Plan: plans/2026-12-25-comment7-rt-floor.md

## Findings
- VERIFIED. The observed population matched the frozen Figure 5 IDs, choices and timestamps. The four threshold counts are 0 / 301 / 514 / 862 for exactly 300 ms, below 310 ms, below 325 ms and below 350 ms, respectively.
- VERIFIED. The mapped simulations contained 27 and 31 exact-floor events. All were moved from below the floor and came from DBM12. The model underpredicted the >300 to <310 ms bin overall and overpredicted each of the next three specified bins.
- VERIFIED. The summary contains pooled, mouse, site, pulse-status, and crossed strata, with all-response denominators for timing and all-draw denominators for nonresponse.

## Reproduction and scope
See `dissemination/comment7_rt_floor_2026-12-25/v001/COMMENT7.md` for the counts, equations by interval, file-level provenance and exact commands. The diagnostics use archived fixed parameters and cannot estimate the floor's effect on fitted urgency.
