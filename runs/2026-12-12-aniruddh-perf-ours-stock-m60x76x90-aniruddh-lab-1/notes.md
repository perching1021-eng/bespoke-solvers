# Run: perf-ours-stock-m60x76x90-aniruddh-lab-12900k (O-014 scorecard v2 timing series, the single final stock re-time; queue job 137)

**Question:** our solver (60×76×90 per box, MESH=60x76x90, run.dims mpi, FFTW measure + wisdom, time.cfl 1.0, laminar start) time per step at size stock (one box), np 1, 2, 4 on the P-cores of `aniruddh-lab-12900k`, for the scorecard's cost per eddy turnover (ADR-0005, ADR-0007).

**Setup:** `bench/perf_channel395.sh aniruddh-lab-12900k stock` from `results/wt-main2` = main 647a824 (clean; PR #49: stock runs ≥ ~10 s at np 4, ours 410 / pimpleFoam 420 steps), 410 steps per run, queue job 137. Solver source identical to the x4/x16 records' main 434e608 (434e608..647a824 changes only comments, a test and a README under `solvers/`). The command is in `record.json`, the pinning evidence in `bindings.txt`.
- 5 repeats per point, 5 warm-up steps excluded.
- Whole machine idle (queue slot X, 1-minute load < 1.0 before each code's series).
- The power limit is managed by thermald (cooling-limited; machine file). In-run monitor lines: package mean 76 °C (max 90 °C), P-cores 4384 MHz (`clocks.txt`).
- Governor `powersave`. The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 93.59 | 0.1 % | 5 |
| 2 | 51.18 | 0.1 % | 5 |
| 4 | 31.36 | 2.7 % | 5 |

**Conclusion:** passes the record-quality gate (spread ≤ 5 %). Per orch (2026-12-12 10:06 UTC) this is the one final stock re-time, used whatever it showed. Earlier attempts, superseded and kept as evidence: perf-ours-stock-m60-attempt1-aniruddh-lab-12900k (205-step runs, passed, max spread 3.7 %).

**Next:** scorecard v2 (`results/eval/scorecard-v2`).
