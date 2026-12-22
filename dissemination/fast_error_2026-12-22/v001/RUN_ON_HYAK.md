# Fast-error reviewer analysis: Hyak runbook

Status: local observed analysis and PSUIM10 smoke tests passed. Production simulations and 120 Z0/Z1 fits have not yet been submitted.

Run from the repository root on Hyak after pulling the commit that contains this file. The login-node task generator is Python 3.6 compatible and does not import the modern fitting modules.

## 1. Validate without submitting

```bash
export PROCESSED_DIR=/gscratch/walkerlab/vaibhav/mouse-pulse-data/processed
python3 -m scripts.slurm.make_fast_error_sz_tasks --check

python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-22_fast_error_sz.csv \
  --state slurm-logs/autosubmit_state_fast_error_sz.json \
  --dry_run
```

The dry run must report 120 pending fits: 10 mice x 2 variants x (`cv0`-`cv4`, `all`).

## 2. Simulate the archived Figure 5 winner

This can run while the refits are queued because it reads only the archived Figure 5 fits.

```bash
mkdir -p slurm-logs
sbatch --parsable --array=0-9 --time=120 \
  --export=ALL,EXTRA_ARGS='--sim-dir /mnt/data/processed/ddm/fast_error_sim_2026-12-22_v1 --n-reps 200 --fit-dir /mnt/data/processed/ddm/fits_joint_power_integrators --variants L1U1V1Z0G1' \
  scripts/slurm/fast_error_sim.slurm
```

Expected output: 10 `.pkl.gz` trial tables and 10 `.json` audit files in `fast_error_sim_2026-12-22_v1`.

## 3. Run the matched Z0/Z1 production fits

```bash
tmux new -s fast-error-sz \
  'python3 scripts/slurm/autosubmit.py --tasks scripts/slurm/tasks_2026-12-22_fast_error_sz.csv --state slurm-logs/autosubmit_state_fast_error_sz.json --watch 10'
```

Detach with `Ctrl-b d`. Check progress with:

```bash
python3 scripts/slurm/autosubmit.py \
  --tasks scripts/slurm/tasks_2026-12-22_fast_error_sz.csv \
  --state slurm-logs/autosubmit_state_fast_error_sz.json \
  --dry_run
squeue -u "$USER"
```

Do not start the next step until the autosubmitter reports 120 done and 0 pending.

## 4. Simulate both completed full-data refits

Use separate output folders so the final summarizer cannot accidentally pool variants.

```bash
sbatch --parsable --array=0-9 --time=120 \
  --export=ALL,EXTRA_ARGS='--sim-dir /mnt/data/processed/ddm/fast_error_sim_sz0_2026-12-22_v1 --n-reps 200 --fit-dir /mnt/data/processed/ddm/fits_fast_error_sz_2026-12-22_v1 --variants L1U1V1Z0G1' \
  scripts/slurm/fast_error_sim.slurm

sbatch --parsable --array=0-9 --time=120 \
  --export=ALL,EXTRA_ARGS='--sim-dir /mnt/data/processed/ddm/fast_error_sim_sz1_2026-12-22_v1 --n-reps 200 --fit-dir /mnt/data/processed/ddm/fits_fast_error_sz_2026-12-22_v1 --variants L1U1V1Z1G1' \
  scripts/slurm/fast_error_sim.slurm
```

## 5. Check completeness on Hyak

```bash
find "$PROCESSED_DIR/ddm/fits_fast_error_sz_2026-12-22_v1" -maxdepth 1 -name '*.pkl' -type f | wc -l
find "$PROCESSED_DIR/ddm/fast_error_sim_2026-12-22_v1" -maxdepth 1 -type f | wc -l
find "$PROCESSED_DIR/ddm/fast_error_sim_sz0_2026-12-22_v1" -maxdepth 1 -type f | wc -l
find "$PROCESSED_DIR/ddm/fast_error_sim_sz1_2026-12-22_v1" -maxdepth 1 -type f | wc -l
```

Expected counts are 120, 20, 20, and 20 respectively. No `.pkl`, `.pkl.gz`, or `.json` output should be empty.

## 6. Sync through the established one-way fit workflow

Run where the local `/mnt/data` copy and SSH access to Hyak are both available:

```bash
bash scripts/sync_ddm_data.sh status
bash scripts/sync_ddm_data.sh pull
```

The sync script treats all four new processed-data folders as Hyak-owned fit/derived outputs, excludes active `.tmp` and `.ckpt` files, and leaves inputs untouched.

After syncing, the repository-side finalization commands are:

```bash
.venv/bin/python -m scripts.ddm.fast_error_analysis summarize-fits \
  --fits /mnt/data/processed/ddm/fits_fast_error_sz_2026-12-22_v1 \
  --output dissemination/fast_error_2026-12-22/v001

.venv/bin/python -m scripts.ddm.fast_error_analysis summarize-simulations \
  --simulation winner=/mnt/data/processed/ddm/fast_error_sim_2026-12-22_v1 \
  --simulation refit_Z0=/mnt/data/processed/ddm/fast_error_sim_sz0_2026-12-22_v1 \
  --simulation refit_Z1=/mnt/data/processed/ddm/fast_error_sim_sz1_2026-12-22_v1 \
  --output dissemination/fast_error_2026-12-22/v001
```
