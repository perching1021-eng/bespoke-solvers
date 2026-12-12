# Run: perf-ours-stock-m60x76x90-attempt1-aniruddh-lab-12900k (SUPERSEDED stock attempt, O-014)

**Question:** T-018: our solver's time per step at stock (60x76x90 per box, run.dims mpi, time.cfl 1.0, FFTW measure+wisdom), aniruddh-lab-12900k.

**Setup:** `bench/perf_channel395.sh` from `results/wt-main` = main 434e608 (clean), queue job 130, 205 steps per run (the pre-PR #49 stock length), 5 repeats per np, 5 warm-up steps, np 1, 2, 4 pinned to P-cores of `aniruddh-lab-12900k`, whole machine idle. thermald-managed power (machine file); in-run monitor lines: package mean 79 °C (max 98 °C), P-cores 4347 MHz (`clocks.txt`). The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 93.62 | 0.2 % | 5 |
| 2 | 51.38 | 0.4 % | 5 |
| 4 | 31.45 | 3.7 % | 5 |

**Conclusion:** passes the spread gate (max 3.7 % at np 4), but PR #49 lengthens the stock runs of both codes, so ours is re-timed too, with the same procedure as pimpleFoam. Superseded by the single final stock re-time (queue job 137, main 647a824, PR #49: stock runs ≥ ~10 s at np 4, both codes), whose result is used whatever it shows (orch, 2026-12-12 10:06 UTC). Not in the scorecard; listed so the report shows every attempt.

**Next:** none (kept as evidence).
