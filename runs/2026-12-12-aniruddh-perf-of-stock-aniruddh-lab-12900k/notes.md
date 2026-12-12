# Run: perf-of-stock-aniruddh-lab-12900k (O-014 scorecard v2 timing series, the single final stock re-time; queue job 137)

**Question:** pimpleFoam (stock numerics, dt 0.2, tiled turbulent start, stock mesh) time per step at size stock (one box), np 1, 2, 4 on the P-cores of `aniruddh-lab-12900k`, for the scorecard's cost per eddy turnover (ADR-0005, ADR-0007).

**Setup:** `bench/perf_channel395.sh aniruddh-lab-12900k stock` from `results/wt-main2` = main 647a824 (clean; PR #49: stock runs ≥ ~10 s at np 4, ours 410 / pimpleFoam 420 steps), 420 steps per run, queue job 137. Solver source identical to the x4/x16 records' main 434e608 (434e608..647a824 changes only comments, a test and a README under `solvers/`). The command is in `record.json`, the pinning evidence in `bindings.txt`.
- 5 repeats per point, 5 warm-up steps excluded.
- Whole machine idle (queue slot X, 1-minute load < 1.0 before each code's series).
- The power limit is managed by thermald (cooling-limited; machine file). In-run monitor lines: package mean 80 °C (max 100 °C), P-cores 4162 MHz (`clocks.txt`).
- Governor `powersave`. The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 71.09 | 0.2 % | 5 |
| 2 | 41.71 | 1.0 % | 5 |
| 4 | 29.25 | 1.9 % | 5 |

**Conclusion:** passes the record-quality gate (spread ≤ 5 %). Per orch (2026-12-12 10:06 UTC) this is the one final stock re-time, used whatever it showed. Earlier attempts, superseded and kept as evidence: perf-of-stock-attempt1-aniruddh-lab-12900k (np 4 spread 8.3 %), perf-of-stock-attempt2-aniruddh-lab-12900k (7.7 %), both 105-step runs.

**Next:** scorecard v2 (`results/eval/scorecard-v2`).
