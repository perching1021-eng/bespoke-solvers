# Run: perf-of-stock-attempt2-aniruddh-lab-12900k (SUPERSEDED stock attempt, O-014)

**Question:** T-018: pimpleFoam (stock numerics, dt 0.2, tiled turbulent start) time per step at stock, aniruddh-lab-12900k.

**Setup:** `bench/perf_channel395.sh` from `results/wt-main` = main 434e608 (clean), queue job 132, 105 steps per run (the pre-PR #49 stock length), 5 repeats per np, 5 warm-up steps, np 1, 2, 4 pinned to P-cores of `aniruddh-lab-12900k`, whole machine idle. thermald-managed power (machine file); in-run monitor lines: package mean 92 °C (max 92 °C), P-cores 4420 MHz (`clocks.txt`). The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 71.82 | 0.9 % | 5 |
| 2 | 41.62 | 4.0 % | 5 |
| 4 | 29.09 | 7.7 % | 5 |

**Conclusion:** np 4 fails the 5 % spread gate again (7.7 %), same cause as attempt 1 (3-s runs); the fix is longer stock runs for both codes (PR #49), not a gate change. Superseded by the single final stock re-time (queue job 137, main 647a824, PR #49: stock runs ≥ ~10 s at np 4, both codes), whose result is used whatever it shows (orch, 2026-12-12 10:06 UTC). Not in the scorecard; listed so the report shows every attempt.

**Next:** none (kept as evidence).
