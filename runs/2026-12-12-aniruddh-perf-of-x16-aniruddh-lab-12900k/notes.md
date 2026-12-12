# Run: perf-of-x16-aniruddh-lab-12900k (O-014 scorecard v2 timing series, T-018 recipe)

**Question:** time per step of pimpleFoam (stock numerics, dt 0.2, tiled turbulent start; OpenFOAM v2606 built on this machine) at size x16 (the stock box replicated 4×4 in $x, z$), np 1, 2, 4 on the
P-cores of `aniruddh-lab-12900k`, for the scorecard's cost per eddy turnover (ADR-0005, ADR-0007).

**Setup:** `bench/perf_channel395.sh aniruddh-lab-12900k` (`OF_ONLY=1`), queue job
130, from `results/wt-main` = main 434e608. The command is in `record.json` and the pinning evidence in `bindings.txt`.
- 5 repeats per point, 5 warm-up steps excluded.
- Whole machine idle (queue slot X, 1-minute load < 1.0 before the series).
- The power limit is managed by thermald (cooling-limited; machine file): the package averaged 79 °C (max 100 °C)
  and the P-cores 4005 MHz over the series (`clocks.txt`).
- Governor `powersave`. The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 1604.74 | 0.1 % | 5 |
| 2 | 1210.00 | 0.3 % | 5 |
| 4 | 963.16 | 0.9 % | 5 |

All points pass the record-quality gate (5 repeats, spread ≤ 5 %). The speedup is quoted only from the scorecard (`bench/score.py`), not from
this record.
