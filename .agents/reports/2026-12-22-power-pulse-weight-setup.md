# Report: matched pulse-weight extension setup for the Figure 5 winner
Date: 2026-12-22   Agent: Codex   Commit: 662f426
Plan: plans/2026-12-22-power-lu-pulse-weight.md

## Question
Can the existing motion-energy pulse decomposition support exactly matched shared and early/middle/late pulse-weight extensions of `power_leak_urgency`, without changing no-pulse inputs or archived Figure 5/6 outputs?

## Summary
The isolated 180-fit and 30-simulation workflow is implemented and locally audited. The exact responded-only Figure 5 population is 25,493 trials from 10 mice: 14,014 controls and 11,479 pulse trials. Unit pulse weights reconstruct the original input within one float32 epsilon and give bitwise-identical simulated choices/RTs and exactly identical likelihood in the real-fit PSUIM10 matched-draw smoke test. A pre-existing numerical control-channel residual was found and fixed in the opt-in pulse-weight path so changing weights now leaves controls bitwise unchanged.

## Findings
- VERIFIED: Figure 5 input has 25,493 responded trials, 10 mice, 14,014 controls and 11,479 pulse trials. UW mice expose timing groups 1/2/3 and UCLA mice 1/2. Source: `dissemination/power_lu_pulse_weight_2026-12-22/v001/figure5_population_audit.csv`, produced by `.venv/bin/python -m scripts.ddm.power_lu_pulse_weight audit --output dissemination/power_lu_pulse_weight_2026-12-22/v001`.
- VERIFIED: all archived full-data winner fits use `L1U1V1Z0G1`, power front end, fast-only guesses, 15 repetitions and responded-only 9-bin QMLE. Source: the same audit and `/mnt/data/processed/ddm/fits_joint_power_integrators/<mouse>_L1U1V1Z0G1_all.pkl`.
- VERIFIED: shared-unit and timing-unit channels reconstruct the direct input with maximum absolute error `1.1920929e-07` (one float32 epsilon). With seed 12345 and the saved PSUIM10 full-fit parameters, all simulated RTs and choices are bitwise identical and NLL is exactly equal across direct/shared/timing representations. Source: `analysis_contract.json` and the audit command above.
- VERIFIED: the prior opt-in motion-energy pulse decomposition left a tiny nonzero pulse channel on control trials (maximum `1.19185046e-07`, RMS `2.540829e-08`; approximately float32 roundoff). `select()` now sets pulse channels exactly to zero and preserves the original trace as the base for controls. This affects only calls using `pulse_weight` or `pulse_times`. Source: inline audit command recorded in this work session and `scripts/ddm/fit_mouse_ddm.py`.
- VERIFIED: the task table has 180 unique outputs: three model families x 10 mice x five folds plus full data. The standard-library `--check` works without loading NumPy pickles and is Python-3.6 compatible. Source: `scripts/slurm/tasks_2026-12-22_power_lu_pulse_weight.csv`; command `python3 -m scripts.slurm.make_power_lu_pulse_weight_tasks --check`.
- VERIFIED: the fixed-fit bundle path reproduces four of five archived PSUIM10 held-out NLLs to floating precision on CPU; cv2 differs from its saved GPU score by 0.0123 NLL. The workflow keeps saved NLL primary and records the backend reproduction residual explicitly in component tables. Source: temporary two-repetition end-to-end smoke using `simulate_command(6, ..., 2, 2)`.

## What didn't work
- `pytest` is not installed in the pinned local `.venv`; no package was installed. The three focused test functions were imported and executed directly, and all passed.
- Requiring bitwise equality of decomposed versus direct input arrays was too strict because channels are cast separately. The scientifically relevant matched-draw outcomes and likelihood were exactly equal in the real-fit smoke; trace reconstruction is bounded by one float32 epsilon.
- The first Hyak simulation array (`44551501`) failed uniformly before simulation because `pulse_leak_urgency_signatures.observed()` read a local processed trial table that was not part of the cluster mount. The exact 23,229 Figure 6C trial IDs are now frozen in `dissemination/power_lu_pulse_weight_2026-12-22/v001/figure6c_trial_ids.csv` (SHA-256 `cd94d9e469df5920925dc992c0b388e760deb31bf299a9d42aae37248b261937`), and simulation reads that tracked manifest instead.
- The detached watcher attempted a Singularity smoke on the login node, where Hyak's mount hook requires compute-node `/var/run/slurm` paths. That step was removed; bundle jobs perform the fit and score audits themselves.

## How to reproduce
```bash
.venv/bin/python -m scripts.ddm.power_lu_pulse_weight audit \
  --output dissemination/power_lu_pulse_weight_2026-12-22/v001
python3 -m scripts.slurm.make_power_lu_pulse_weight_tasks --check
```

Hyak smoke, autosubmission, detached follow-up simulation and sync commands are in `dissemination/power_lu_pulse_weight_2026-12-22/v001/RUN_ON_HYAK.md`.

## Caveats
- No new model has yet been fitted. There are no scientific score or bias-gap results at this stage.
- The October shared-pulse-weight fits used the older roundoff-level control channel. The residual is tiny, but those archived fits were not rerun here; do not claim exact control invariance for them.
- Full production aggregation and figure inspection remain pending the Hyak outputs.
- Statistical and visualization workflow checks followed the repository's pinned Scientific Skills guidance (Kassis et al., 2026, arXiv:2609.00065v2); all project-specific claims above remain tied to the listed local files and commands.

## Open questions and next steps
- [ ] Run and validate the six PSUIM10 smoke fits on Hyak.
- [ ] Run all 180 fits and 30 fixed-fit scoring/simulation jobs.
- [ ] Sync outputs, aggregate into `v002`, inspect plots, and write the Results-ready scientific report.

