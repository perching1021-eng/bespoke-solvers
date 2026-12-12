# Run: o014-ours-x16-inj20-long-lab-12900k (O-014 scorecard v2 comm records, queue job 140)

**Question:** O-014: per-step MPI traffic of our solver at x16 (60x76x90 per box, run.dims mpi), np 4, inject 20 us. Feeds the scorecard's section-5 projection (per-step message plan) and, for the inj20 records, the measured latency exposure; not a perf-gate record.

**Setup:** `bench/run_scaling.py --mpicount` from `results/wt-main` = main 434e608 (clean), np 4 pinned `--bind-to core --map-by core` on the P-cores of `aniruddh-lab-12900k`, 60x76x90 per box, run.dims mpi, 60 steps, 3 repeat(s), 5 warm-up steps, injected latency 20 µs per call. Whole machine idle (queue slot X). Same recipe as O-004 on the laptop: a long and a short run per size, so the once-per-run exchanges cancel in the difference (pair: `ours-x16-short`). Power is thermald-managed (machine file); package mean 93 °C (max 100 °C), P-cores 4201 MHz over the job-140 window (in-run monitor lines). The hostname is replaced by the machine id.

**Result** (median run, per rank):

| median ms/step | spread | MPI time (mean rank) | injected delay (mean rank) |
|---|---|---|---|
| 665.77 | 0.7 % | 3.02 s | 0.09 s |

| category | calls | MB |
|---|---|---|
| p2p_send | 3035 | 810.7 |
| p2p_recv | 3035 | 810.7 |
| wait | 1093 | 0.0 |
| collective | 263 | 0.0 |
| alltoall | 724 | 4754.1 |

**Conclusion:** raw counts per run; `bench/score.py` differences the long and short runs into the per-step plan.

**Next:** scorecard v2 (`results/eval/scorecard-v2`).
