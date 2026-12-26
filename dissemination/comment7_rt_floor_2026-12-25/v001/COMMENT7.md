# Comment 7 — Trial-level response-time floor

The fixed Figure 5 winner predicts a small point mass at 300 ms. The data have zero exact-floor events at their saved precision. The model underpredicts the first 10 ms above the floor and overpredicts the next bins. In particular, the close cumulative match below 325 ms combines errors on opposite sides of 310 ms.

| RT bin | Observed count (% of 25,493) | Seed 0 expected count per run (% of eligible responses) | Seed 1 expected count per run (% of eligible responses) |
|---|---:|---:|---:|
| Exactly 300 ms | 0 (0.0000%) | 0.90 (0.0041%) | 1.03 (0.0047%) |
| >300 to <310 ms | 301 (1.181%) | 186.60 (0.855%) | 187.13 (0.857%) |
| 310 to <325 ms | 213 (0.836%) | 269.63 (1.235%) | 266.23 (1.219%) |
| 325 to <350 ms | 348 (1.365%) | 413.63 (1.894%) | 415.07 (1.901%) |
| 350 to <400 ms | 782 (3.068%) | 735.83 (3.370%) | 743.70 (3.406%) |

Including exact-floor responses, the observed cumulative fractions at <310, <325, and <350 ms were 1.181%, 2.016%, and 3.381%. The corresponding fractions were 0.859%, 2.093%, and 3.988% for seed 0 and 0.862%, 2.081%, and 3.982% for seed 1. The model had 655,100 and 655,117 responses out of 764,790 draws per seed. Nonresponses were 14.342% and 14.340% of all draws. The observed denominator is conditional on responding because the Figure 5 joint input contains eligible recorded responses.

The mapper moved all 27 and 31 exact-floor model responses from below 300 ms. All came from DBM12 at UW, split 13 no pulse / 14 pulse in seed 0 and 15 / 16 in seed 1. There were no observed or mapped simulated responses below the floor. The first 10 ms deficit held in both pooled pulse-status groups. By site, the model underpredicted this window at UCLA (0.71–0.72% versus 1.55%) and overpredicted it at UW (1.10–1.11% versus 0.63%).

The observed audit reproduced 25,493 unique IDs, with 14,014 no pulse and 11,479 pulse responses. Counts at exactly 0.300 s and below 0.310, 0.325, and 0.350 s were 0, 301, 514, and 862, respectively. Pulse status comes from the scheduled-pulse field. The CSV gives actual denominators, simulated counts divided by 30 for one run on the original trial set, and pooled and stratified results by mouse, site, and pulse status.

[Counts and fractions](rt_floor_counts.csv) · [Overlay plot](rt_floor_overlay.svg) · [Fit hashes and trial-level file manifest](settings.json)

## Reproduction

Base commit `cefbd42`. The simulation uses the archived joint motion-energy inputs, original per-mouse full-data fits `fits_joint_power_integrators/<mouse>_L1U1V1Z0G1_all.pkl`, 300 ms floor, and 5 s cutoff. Parameters were held fixed. Fresh CPU/Numba predictions used 30 repetitions per master seed, with mouse seeds derived using CRC32 of `mouse|seed`. The original optimizer used 15 simulation repetitions per likelihood evaluation. No model fitting or likelihood scoring was performed for this check.

The trial-level NPZ files are under `/mnt/data/processed/ddm/comment7_rt_floor_trials_2026-12-25_v1/`, with paths and checksums in `settings.json`. They contain native float64 RTs before and after mapping, the move-to-floor flag, and mapped response status for each draw. The observed timestamps came from the stored input array at its original precision. Exact-floor comparisons use the corresponding RT dtype. The pre-mapping RT is the simulator output after the guess process, before either floor or cutoff.

```bash
export CUDA_VISIBLE_DEVICES='' NUMBA_NUM_THREADS=2 OMP_NUM_THREADS=2
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg
.venv/bin/python -m scripts.paper.comment7_rt_floor --seed 0
.venv/bin/python -m scripts.paper.comment7_rt_floor --seed 1
.venv/bin/python -m scripts.paper.comment7_rt_floor --collect --output NEW_VERSIONED_DIRECTORY
```
