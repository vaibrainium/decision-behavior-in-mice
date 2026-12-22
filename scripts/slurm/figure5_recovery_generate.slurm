#!/bin/bash
# Generate one fixed CPU synthetic train/test pair per array task.  The 120
# sidecars are combined by --finalize-datasets only after every task succeeds.
# Never add --nv: cross-GPU synthesis was the source of an earlier pairing bug.

#SBATCH --job-name=f5rec_gen
#SBATCH -p ckpt-all
#SBATCH -A walkerlab
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --gpus=1
#SBATCH --mem=16G
#SBATCH --time=02:00:00
#SBATCH --requeue
#SBATCH -o slurm-logs/%x_%A_%a.out
#SBATCH -e slurm-logs/%x_%A_%a.err

set -euo pipefail

PROJECT_ROOT="${SLURM_SUBMIT_DIR}"
source "${PROJECT_ROOT}/.env"
: "${CLUSTER_DATA_PATH:?set CLUSTER_DATA_PATH in .env}" "${SIF_PATH:?set SIF_PATH in .env}"

module load singularity
singularity exec \
    --bind "${CLUSTER_DATA_PATH}":/mnt/data \
    --bind "${PROJECT_ROOT}":/src \
    "${SIF_PATH}" \
    bash -c "cd /src && export PYTHONPATH=/src && python3 -m scripts.ddm.figure5_model_recovery --generate-job ${SLURM_ARRAY_TASK_ID}"
