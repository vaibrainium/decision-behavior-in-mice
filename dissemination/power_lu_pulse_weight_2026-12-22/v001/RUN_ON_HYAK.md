# Hyak runbook: power-law winner pulse weights

Run from the repository root after pulling the implementation commit. These
outputs are new; the archived Figure 5 and Figure 6 folders are not modified.

## 1. Validate the tracked task table

```bash
python3 -m scripts.slurm.make_power_lu_pulse_weight_tasks --check
```

Expected: 180 tasks total, 60 in each of `PW_power_ref`,
`PW_power_shared`, and `PW_power_timing`.

## 2. Submit the six-task PSUIM10 smoke run

```bash
mkdir -p slurm-logs

sbatch --parsable --array=6,56 --time=720 \
  --export=ALL,EXTRA_ARGS='--responded_only --guess_model fast_only --inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --n_reps 15 --front_end power --variants L1U1V1Z0G1 --splits cv0 cv1 cv2 cv3 cv4 all --warm_start_from ddm/fits_joint_power_integrators --out_dir ddm/fits_power_lu_pulse_weight_ref_2026-12-22_v1' \
  scripts/slurm/fit_mouse_ddm.slurm

sbatch --parsable --array=6,56 --time=960 \
  --export=ALL,EXTRA_ARGS='--responded_only --guess_model fast_only --inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --n_reps 15 --front_end power --variants L1U1V1Z0G1 --splits cv0 cv1 cv2 cv3 cv4 all --warm_start_from ddm/fits_joint_power_integrators --out_dir ddm/fits_power_lu_pulse_weight_shared_2026-12-22_v1 --pulse_weight' \
  scripts/slurm/fit_mouse_ddm.slurm

sbatch --parsable --array=6,56 --time=1440 \
  --export=ALL,EXTRA_ARGS='--responded_only --guess_model fast_only --inputs ddm/ddm_inputs_global_ucla_nofreeze.npz --n_reps 15 --front_end power --variants L1U1V1Z0G1 --splits cv0 cv1 cv2 cv3 cv4 all --warm_start_from ddm/fits_joint_power_integrators --out_dir ddm/fits_power_lu_pulse_weight_timing_2026-12-22_v1 --pulse_time_weights' \
  scripts/slurm/fit_mouse_ddm.slurm
```

After those six files exist, validate that all three models fit and that the
stored and recomputed held-out score for PSUIM10 cv0 are identical:

```bash
module load singularity
source .env
singularity exec --nv \
  --bind "${CLUSTER_DATA_PATH}":/mnt/data \
  --bind "$(pwd)":/src \
  "${SIF_PATH}" \
  bash -c 'cd /src && export PYTHONPATH=/src && python3 -m scripts.ddm.power_lu_pulse_weight smoke --mouse PSUIM10 --output slurm-logs/power_lu_pulse_weight_smoke.csv'
```

## 3. Start all remaining fits and the detached follow-up watcher

The autosubmitter skips the six completed smoke files.

```bash
python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-22_power_lu_pulse_weight.csv \
  --state slurm-logs/autosubmit_state_power_lu_pulse_weight.json \
  --dry_run

tmux new-session -d -s pw-power-fits \
  "python3 scripts/slurm/autosubmit.py --tasks scripts/slurm/tasks_2026-12-22_power_lu_pulse_weight.csv --state slurm-logs/autosubmit_state_power_lu_pulse_weight.json --watch 10 > slurm-logs/power_lu_pulse_weight_autosubmit.log 2>&1"

tmux new-session -d -s pw-power-followup \
  "bash scripts/slurm/watch_power_lu_pulse_weight.sh > slurm-logs/power_lu_pulse_weight_followup.log 2>&1"
```

The follow-up watcher waits for all 180 fit files, reruns the smoke audit,
submits the 30 matched scoring/simulation jobs, and waits for their bundles.
You do not need to remain logged in.

Monitor without attaching:

```bash
tail -f slurm-logs/power_lu_pulse_weight_autosubmit.log
tail -f slurm-logs/power_lu_pulse_weight_followup.log
squeue -u "$USER"
```

Completion checks:

```bash
source .env
for d in \
  fits_power_lu_pulse_weight_ref_2026-12-22_v1 \
  fits_power_lu_pulse_weight_shared_2026-12-22_v1 \
  fits_power_lu_pulse_weight_timing_2026-12-22_v1; do
  find "${CLUSTER_DATA_PATH}/processed/ddm/${d}" -maxdepth 1 -type f -name '*.pkl' | wc -l
done
find "${CLUSTER_DATA_PATH}/processed/ddm/power_lu_pulse_weight_sim_2026-12-22_v1" \
  -maxdepth 1 -type f -name '*.pkl' | wc -l
```

Expected: `60`, `60`, `60`, then `30`.

## 4. Sync back with the repository's normal workflow

From the local analysis container:

```bash
bash scripts/sync_ddm_data.sh status
bash scripts/sync_ddm_data.sh pull
```

Then aggregate locally:

```bash
.venv/bin/python -m scripts.ddm.power_lu_pulse_weight analyze \
  --sim-dir /mnt/data/processed/ddm/power_lu_pulse_weight_sim_2026-12-22_v1 \
  --output dissemination/power_lu_pulse_weight_2026-12-22/v002
```

Use `v002` because `v001` contains the preregistered audit/run contract. The
aggregator refuses to overwrite existing tables.
