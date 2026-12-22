#!/bin/bash
# One fixed-fit fast-error simulation per array task. Run from the repository
# root after sourcing the same .env used by fit_mouse_ddm.slurm.

#SBATCH --job-name=fast_err
#SBATCH -p ckpt-all
#SBATCH -A walkerlab
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --gpus=1
#SBATCH --mem=32G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH -o slurm-logs/%x_%A_%a.out
#SBATCH -e slurm-logs/%x_%A_%a.err

set -euo pipefail

PROJECT_ROOT="${SLURM_SUBMIT_DIR}"
source "${PROJECT_ROOT}/.env"
: "${CLUSTER_DATA_PATH:?set CLUSTER_DATA_PATH in .env}" "${SIF_PATH:?set SIF_PATH in .env}"
EXTRA_ARGS="${EXTRA_ARGS:-}"

module load singularity

singularity exec --nv \
    --bind "${CLUSTER_DATA_PATH}":/mnt/data \
    --bind "${PROJECT_ROOT}":/src \
    "${SIF_PATH}" \
    bash -c "cd /src && export PYTHONPATH=/src && python3 -m scripts.ddm.fast_error_analysis simulate --job_id ${SLURM_ARRAY_TASK_ID} ${EXTRA_ARGS}"
