# Run: perf-ours-x16-m60x76x90-aniruddh-lab-12900k (O-014 scorecard v2 timing series, T-018 recipe)

**Question:** time per step of our solver (60×76×90 per box, `MESH=60x76x90`, run.dims mpi, FFTW measure + wisdom, `time.cfl` 1.0, laminar start) at size x16 (the stock box replicated 4×4 in $x, z$), np 1, 2, 4 on the
P-cores of `aniruddh-lab-12900k`, for the scorecard's cost per eddy turnover (ADR-0005, ADR-0007).

**Setup:** `bench/perf_channel395.sh aniruddh-lab-12900k` (`MESH=60x76x90 OURS_ONLY=1 DIMS=mpi`), queue job
130, from `results/wt-main` = main 434e608. The command is in `record.json` and the pinning evidence in `bindings.txt`.
- 5 repeats per point, 5 warm-up steps excluded.
- Whole machine idle (queue slot X, 1-minute load < 1.0 before the series).
- The power limit is managed by thermald (cooling-limited; machine file): the package averaged 76 °C (max 98 °C)
  and the P-cores 4112 MHz over the series (`clocks.txt`).
- Governor `powersave`. The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 1647.53 | 0.1 % | 5 |
| 2 | 1002.86 | 0.0 % | 5 |
| 4 | 662.69 | 1.1 % | 5 |

All points pass the record-quality gate (5 repeats, spread ≤ 5 %). The speedup is quoted only from the scorecard (`bench/score.py`), not from
this record.
