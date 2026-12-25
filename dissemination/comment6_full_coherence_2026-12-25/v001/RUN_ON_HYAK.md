# Comment 6 reduced joint cross-validation

The task table contains 42 archived families × 10 mice × five original folds. The three 700-index batches use offsets so the shared wrapper can submit all tasks with one watcher state. The fit paths are isolated from the manuscript fits. Each job also scores its original fit on the identical reduced test rows before refitting.

## Stage the files

If the Comment 6 code has not been pushed to the repository, copy the four runtime files from the local `/src` checkout. This command works in Fish and Bash. It keeps a backup of any changed destination file.

```bash
cd /src
rsync -aR --backup --suffix=.pre-comment6 \
  scripts/ddm/fit_mouse_ddm.py \
  scripts/ddm/comment6_reduced_cv.py \
  scripts/paper/comment6_fast_guess.py \
  dissemination/comment6_full_coherence_2026-12-25/v001/refit_tasks.csv \
  vthakur@klone.hyak.uw.edu:decision-behavior-in-mice/
```

## Submit on Hyak

Run from the repo in Bash:

```bash
cd ~/decision-behavior-in-mice
source .env
mkdir -p slurm-logs
export PROCESSED_DIR=/gscratch/walkerlab/vaibhav/mouse-pulse-data/processed
mkdir -p "$PROCESSED_DIR/ddm/fits_comment6_no_full_coherence_2026-12-25_v1"
export MODULE=scripts.ddm.comment6_reduced_cv

python3 scripts/slurm/autosubmit.py \
  --tasks dissemination/comment6_full_coherence_2026-12-25/v001/refit_tasks.csv \
  --state slurm-logs/autosubmit_state_comment6_reduced_cv.json \
  --dry_run
```

The three batch lines should account for 2,100 tasks. The dry run only previews the first wave allowed by the queue limit. Start the watcher:

```bash
tmux new-session -d -s comment6-reduced-cv \
  'cd ~/decision-behavior-in-mice && source .env &&
   export PROCESSED_DIR=/gscratch/walkerlab/vaibhav/mouse-pulse-data/processed &&
   export MODULE=scripts.ddm.comment6_reduced_cv &&
   python3 scripts/slurm/autosubmit.py --tasks dissemination/comment6_full_coherence_2026-12-25/v001/refit_tasks.csv --state slurm-logs/autosubmit_state_comment6_reduced_cv.json --watch 10 > slurm-logs/comment6_reduced_cv.log 2>&1'
```

Keep `slurm-logs` on lab scratch as in the Figure 5 recovery retry. Check the watcher before resubmitting. Each fit is checkpointed. A completed fit is checked against the archived input and both reduced trial-ID hashes.

```bash
tail -f slurm-logs/comment6_reduced_cv.log
```

Exit `tail` with Ctrl-C. The watcher stays in tmux. Look for 2,100 total completed tasks across all three batches and check for any `gave_up` entries before pulling.

When the run is complete, run this scoped pull from the local project environment. This block also works from Fish:

```bash
bash -c '
cd /src || exit 1
run=fits_comment6_no_full_coherence_2026-12-25_v1
local_dir="/mnt/data/processed/ddm/$run"
remote_dir="vthakur@klone.hyak.uw.edu:/gscratch/walkerlab/vaibhav/mouse-pulse-data/processed/ddm/$run"
mkdir -p "$local_dir" &&
env REMOTE="$remote_dir" LOCAL_DDM="$local_dir" bash scripts/sync_ddm_data.sh pull
'
```

Then collect the local results:

```bash
.venv/bin/python -m scripts.ddm.comment6_reduced_cv --collect
```

The collector writes the fit audit and exact missing-output paths. It produces the final rankings only when all expected cells exist and pass the score and identity checks.
