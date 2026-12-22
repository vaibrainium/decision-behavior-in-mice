#!/bin/bash
# Short CPU-side audit/validation command inside the pinned project container.
# Set RECOVERY_ARGS, e.g. '--validate-jobs 0 1 2 3 4 5'.

#SBATCH --job-name=f5rec_check
#SBATCH -p ckpt-all
#SBATCH -A walkerlab
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --gpus=1
#SBATCH --mem=12G
#SBATCH --time=00:30:00
#SBATCH -o slurm-logs/%x_%j.out
#SBATCH -e slurm-logs/%x_%j.err

set -euo pipefail
PROJECT_ROOT="${SLURM_SUBMIT_DIR}"
source "${PROJECT_ROOT}/.env"
: "${CLUSTER_DATA_PATH:?set CLUSTER_DATA_PATH in .env}" "${SIF_PATH:?set SIF_PATH in .env}"
: "${RECOVERY_ARGS:?set RECOVERY_ARGS}"
module load singularity
singularity exec \
    --bind "${CLUSTER_DATA_PATH}":/mnt/data \
    --bind "${PROJECT_ROOT}":/src \
    "${SIF_PATH}" \
    bash -c "cd /src && export PYTHONPATH=/src && python3 -m scripts.ddm.figure5_model_recovery ${RECOVERY_ARGS}"
