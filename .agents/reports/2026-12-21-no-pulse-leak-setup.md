# Report: No-pulse leak comparison setup and Figure 5 time constants
Date: 2026-12-21   Agent: Codex   Commit: `d853d9c`
Plan: `plans/2026-12-21-no-pulse-leak-comparison.md`

## Question
Can the exact Figure 3 control trials support a matched zero-versus-free leak comparison, and what leak time constants are stored for the winning Figure 5 joint model relative to Figure 4E?

## Summary
The exact 14,014-trial, 10-mouse Figure 3 population and all 50 original ACC-ME fold counts were reconstructed and verified. A separate 120-job production table and a summarizer are ready; a reduced one-mouse CPU smoke test passed, but production fits were not launched because this container has neither CUDA nor Slurm access and repository policy requires an author-run cluster command. The saved Figure 5 winner has median lambda 1.168 s^-1 and median tau 0.864 s (range 0.674-7.711 s); no estimate is within 1% of either 0-5 s^-1 bound. Nine of ten fitted taus lie inside Figure 4E's descriptive 0.45-3.73 s bootstrap interval, but the estimands differ and use overlapping data. Archived fixed-fit readouts show that neither the no-leak joint model nor the Figure 5 winner reproduces the observed Figure 4E time course.

## Findings
- **VERIFIED:** The original analysis input is `/mnt/data/processed/ddm/ddm_inputs_global.npz`; selecting responded rows with `sched_pulse_type == 0` gives 14,014 unique trial IDs from 10 mice. Choices and RTs match `/mnt/data/processed/valid_data.csv`, and every mouse x fold count matches `dissemination/reviewer_2026-11-13/control_fold_inventory.csv`. Source: `dissemination/no_pulse_leak_comparison_2026-12-21_v1/{manifest.json,trial_inventory.csv.gz,per_mouse_fold_counts.csv,figure3_acc_me_fit_inventory.csv}`; command below.
- **VERIFIED:** The later `ddm_inputs_global_ucla_nofreeze.npz` archive is identical on all selected control fields, including signal and noise. Of the 14,014 model controls, 792 have raw `is_pulse_trial=True`, but all are `pulse_type=0` schedules with replacement coherence equal to baseline; the authoritative Figure 3 fold definition is `sched_pulse_type=0`. Same source.
- **VERIFIED:** The requested matched models are ACC-ME `L0U0V1Z0G1` (lambda fixed at zero) and `L1U0V1Z0G1` (lambda free 0-5 s^-1), both with urgency off, `s_v` free, fast guesses, responded-only QMLE, and the original control folds. CV uses 15 repetitions and full-control fitting uses 50, matching the corresponding Figure 3 procedures. Optimizer seed is 0 and held-out score seed is 12345 for both. Source: `scripts/slurm/tasks_2026-12-21_no_pulse_leak.csv` and the analysis manifest.
- **VERIFIED:** The local pipeline smoke test fit and scored both variants successfully for PSUIM10 ccv0 on the same 55 held-out trial IDs. It deliberately used one repetition and one optimizer generation and is not a scientific result. Source: `.../smoke_test.json` and `smoke_test_fits.csv`; smoke fits in `/mnt/data/processed/ddm/fits_no_pulse_leak_smoke_2026-12-21_v1/`.
- **VERIFIED:** Figure 5 `power_leak_urgency` lambdas span 0.130-1.484 s^-1 (median 1.168); taus span 0.674-7.711 s (Q1 0.761, median 0.864, Q3 1.358). No lambda is zero/infinite tau and none is within 0.05 s^-1 of the lower or upper bound. Individual values are in `.../figure5_power_leak_urgency_time_constants.csv`; source fits are `/mnt/data/processed/ddm/fits_joint_power_integrators/<mouse>_L1U1V1Z0G1_all.pkl` with per-file hashes.
- **VERIFIED:** Nine of ten model taus are within Figure 4E's 0.45-3.73 s interval; DBM15 is 7.711 s. This numerical overlap is descriptive only: Figure 4E estimates response-delay dependence of pulse influence on choice, whereas model lambda controls decay of accumulated evidence, and the datasets overlap.
- **VERIFIED:** For post-0.3 s bins, archived normalized-curve RMSE versus data is 1.087 for the no-leak joint model and 1.574 for `power_leak_urgency`. Both become negative earlier/more strongly than observed; the leaky winner is not a reproduction of the observed time course. Source: `dissemination/pulse_dynamics_2026-11-13/all_readouts.csv` and `.../figure4e_model_{readouts,readout_summary}.csv`. This is a descriptive fixed-fit comparison, not independent validation.

## What didn't work
- The first provenance pass assumed raw `is_pulse_trial=False` defined all Figure 3 controls. It stopped on 792 physically unchanged pulse schedules; the audit now documents and retains the historical `sched_pulse_type=0` definition.
- This container reports `torch.cuda.is_available() == False` and has no `sbatch` or `squeue`. Running 120 production fits serially on CPU would not be the repository's normal compute workflow. No production jobs were submitted.

## How to reproduce
From `/src` at commit `d853d9c`:

```bash
.venv/bin/python -m scripts.ddm.no_pulse_leak_comparison prepare \
  --output dissemination/no_pulse_leak_comparison_2026-12-21_v1
.venv/bin/python -m scripts.slurm.make_no_pulse_leak_tasks --check
.venv/bin/python -m scripts.ddm.no_pulse_leak_comparison audit-smoke \
  --output dissemination/no_pulse_leak_comparison_2026-12-21_v1 \
  --fits /mnt/data/processed/ddm/fits_no_pulse_leak_smoke_2026-12-21_v1
```

On Hyak, the author should first dry-run and then launch:

```bash
python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-21_no_pulse_leak.csv \
  --state slurm-logs/autosubmit_state_no_pulse_leak.json \
  --dry_run

tmux new -s no_pulse_leak \
  'python3 scripts/slurm/autosubmit.py --tasks scripts/slurm/tasks_2026-12-21_no_pulse_leak.csv --state slurm-logs/autosubmit_state_no_pulse_leak.json --watch 10'
```

After all 120 outputs exist:

```bash
.venv/bin/python -m scripts.ddm.no_pulse_leak_comparison summarize \
  --output dissemination/no_pulse_leak_comparison_2026-12-21_v1 \
  --fits /mnt/data/processed/ddm/fits_no_pulse_leak_2026-12-21_v1
```

## Caveats
The no-pulse held-out comparison, full-fit lambdas, mouse-level BCa interval, and near-zero objective diagnosis are pending production fits. The reduced smoke scores must not be reported scientifically. Figure 5 taus condition on saved full-data point fits and do not include parameter uncertainty. Figure 4E/model agreement is not a cross-validation test and does not equate the two time constants.

## Analysis procedure reference
The paired sampling-unit and interval plan used the repository's pinned Statistical Analysis skill: Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents*. arXiv:2609.00065. https://doi.org/10.48550/arXiv.2609.00065

## Open questions and next steps
- [ ] Author runs the Hyak dry run and autosubmit command above.
- [ ] Monitor all 120 tasks to completion and audit failures, iteration caps, exact fold counts, and parameter bounds.
- [ ] Run the summarizer and write the final manuscript-ready held-out comparison.
