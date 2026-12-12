# Run: perf-of-stock-attempt1-aniruddh-lab-12900k (SUPERSEDED stock attempt, O-014)

**Question:** T-018: pimpleFoam (stock numerics, dt 0.2, tiled turbulent start) time per step at stock, aniruddh-lab-12900k.

**Setup:** `bench/perf_channel395.sh` from `results/wt-main` = main 434e608 (clean), queue job 130, 105 steps per run (the pre-PR #49 stock length), 5 repeats per np, 5 warm-up steps, np 1, 2, 4 pinned to P-cores of `aniruddh-lab-12900k`, whole machine idle. thermald-managed power (machine file); in-run monitor lines: package mean 83 °C (max 100 °C), P-cores 4300 MHz (`clocks.txt`). The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 71.92 | 0.3 % | 5 |
| 2 | 41.62 | 1.3 % | 5 |
| 4 | 29.19 | 8.3 % | 5 |

**Conclusion:** np 4 fails the 5 % spread gate (8.3 %): one slow repeat in 3-s runs, shorter than thermald's power-limit swings; the medians of attempts 1 and 2 agree within 0.4 %. Superseded by the single final stock re-time (queue job 137, main 647a824, PR #49: stock runs ≥ ~10 s at np 4, both codes), whose result is used whatever it shows (orch, 2026-12-12 10:06 UTC). Not in the scorecard; listed so the report shows every attempt.

**Next:** none (kept as evidence).
