#!/bin/bash
# Wait for all 180 pulse-weight fits, validate the six PSUIM10 smoke outputs,
# submit 30 matched scoring/simulation jobs, and wait for their bundles.
# This script submits jobs; run it explicitly on Hyak, normally in tmux.

set -euo pipefail

PROJECT_ROOT="$(pwd)"
source "${PROJECT_ROOT}/.env"
: "${CLUSTER_DATA_PATH:?set CLUSTER_DATA_PATH in .env}" "${SIF_PATH:?set SIF_PATH in .env}"
HOST_DDM="${CLUSTER_DATA_PATH}/processed/ddm"
SIM_NAME="power_lu_pulse_weight_sim_2026-12-22_v1"
SIM_HOST="${HOST_DDM}/${SIM_NAME}"
SIM_CONTAINER="/mnt/data/processed/ddm/${SIM_NAME}"
FOLDERS=(
  fits_power_lu_pulse_weight_ref_2026-12-22_v1
  fits_power_lu_pulse_weight_shared_2026-12-22_v1
  fits_power_lu_pulse_weight_timing_2026-12-22_v1
)

count_fits() {
  local total=0 folder
  for folder in "${FOLDERS[@]}"; do
    if [[ -d "${HOST_DDM}/${folder}" ]]; then
      total=$((total + $(find "${HOST_DDM}/${folder}" -maxdepth 1 -type f -name '*.pkl' | wc -l)))
    fi
  done
  echo "${total}"
}

while [[ "$(count_fits)" -lt 180 ]]; do
  echo "$(date --iso-8601=seconds): $(count_fits)/180 fits complete"
  sleep 300
done
echo "$(date --iso-8601=seconds): 180/180 fits complete; running smoke audit"

module load singularity
singularity exec --nv \
  --bind "${CLUSTER_DATA_PATH}":/mnt/data \
  --bind "${PROJECT_ROOT}":/src \
  "${SIF_PATH}" \
  bash -c "cd /src && export PYTHONPATH=/src && python3 -m scripts.ddm.power_lu_pulse_weight smoke --mouse PSUIM10 --output slurm-logs/power_lu_pulse_weight_smoke_followup.csv"

if [[ -d "${SIM_HOST}" ]] && find "${SIM_HOST}" -maxdepth 1 -type f | grep -q .; then
  echo "refusing to submit: nonempty simulation directory ${SIM_HOST}" >&2
  exit 1
fi
mkdir -p "${SIM_HOST}"
job=$(sbatch --parsable --array=0-29 --time=240 \
  --export=ALL,EXTRA_ARGS="--sim-dir ${SIM_CONTAINER} --n-reps 200 --block-reps 50" \
  scripts/slurm/power_lu_pulse_weight_sim.slurm)
echo "$(date --iso-8601=seconds): submitted scoring/simulation job ${job}"
sleep 30

simulation_count() {
  find "${SIM_HOST}" -maxdepth 1 -type f -name '*.pkl' | wc -l
}

missing_indices() {
  local families=(reference shared timing)
  local mice=(DBM12 DBM13 DBM14 DBM15 DBM5 DBM6 PSUIM10 PSUIM5 PSUIM6 PSUIM7)
  local index=0 family mouse missing=()
  for family in "${families[@]}"; do
    for mouse in "${mice[@]}"; do
      [[ -f "${SIM_HOST}/${family}_${mouse}.pkl" ]] || missing+=("${index}")
      index=$((index + 1))
    done
  done
  local IFS=,
  echo "${missing[*]}"
}

attempt=1
while [[ "$(simulation_count)" -lt 30 ]]; do
  echo "$(date --iso-8601=seconds): $(simulation_count)/30 simulation bundles complete"
  if ! squeue -h -j "${job}" | grep -q .; then
    if [[ "${attempt}" -ge 3 ]]; then
      echo "simulation jobs incomplete after ${attempt} attempts; missing indices: $(missing_indices)" >&2
      exit 1
    fi
    attempt=$((attempt + 1))
    hours=$((4 * attempt))
    missing="$(missing_indices)"
    job=$(sbatch --parsable --array="${missing}" --time=$((hours * 60)) \
      --export=ALL,EXTRA_ARGS="--sim-dir ${SIM_CONTAINER} --n-reps 200 --block-reps 50" \
      scripts/slurm/power_lu_pulse_weight_sim.slurm)
    echo "$(date --iso-8601=seconds): resubmitted missing simulations ${missing} as ${job} with ${hours} h"
  fi
  sleep 300
done
echo "$(date --iso-8601=seconds): all 30 simulation bundles complete"

