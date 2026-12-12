# Run: o014-of-stock-long-lab-12900k (O-014 scorecard v2 comm records, queue job 140)

**Question:** O-014: per-step MPI traffic of pimpleFoam at stock (stock mesh), np 4, inject 0 us. Feeds the scorecard's section-5 projection (per-step message plan) and, for the inj20 records, the measured latency exposure; not a perf-gate record.

**Setup:** `bench/run_scaling.py --mpicount` from `results/wt-main` = main 434e608 (clean), np 4 pinned `--bind-to core --map-by core` on the P-cores of `aniruddh-lab-12900k`, OpenFOAM stock mesh per box, 105 steps, 3 repeat(s), 5 warm-up steps, injected latency 0 µs per call. Whole machine idle (queue slot X). Same recipe as O-004 on the laptop: a long and a short run per size, so the once-per-run exchanges cancel in the difference (pair: `of-stock-short`). Power is thermald-managed (machine file); package mean 93 °C (max 100 °C), P-cores 4201 MHz over the job-140 window (in-run monitor lines). The hostname is replaced by the machine id.

**Result** (median run, per rank):

| median ms/step | spread | MPI time (mean rank) | injected delay (mean rank) |
|---|---|---|---|
| 29.49 | 7.6 % | 0.35 s | 0.00 s |

| category | calls | MB |
|---|---|---|
| p2p_send | 192208 | 485.4 |
| p2p_recv | 192208 | 485.4 |
| wait | 256241 | 0.0 |
| collective | 40848 | 0.4 |
| alltoall | 3 | 0.0 |
| probe | 1 | 0.0 |

**Caveat:** the timing spread (7.6 %, 3 repeats of a 3-s run) is above the 5 % perf gate. This record is not a perf-gate record; the traffic counts are deterministic, and the spread only enters the latency-exposure base (about 2 ms on a 52 ms/step injected difference).

**Conclusion:** raw counts per run; `bench/score.py` differences the long and short runs into the per-step plan.

**Next:** scorecard v2 (`results/eval/scorecard-v2`).
