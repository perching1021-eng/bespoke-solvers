# Run: perf-ours-x16-aniruddh-lab-12900k (O-014 build cross-check, ADR-0007 C.6 amendment; queue job 135)

**Question:** time per step of our solver with the T-018 recipe (40×50×60 per box, run.dims mpi, FFTW measure + wisdom, `time.cfl` 1.0,
laminar start) at x16 (the stock box replicated 4×4 in $x, z$), np 1, 2, 4 on the P-cores of `aniruddh-lab-12900k`. Paired with the
desktop's `perf-of-x16-aniruddh-lab-12900k` (job 130) and the laptop's 2026-12-11 x16 records, it gives the per-machine speedup at x16
and their disagreement (the build cross-check; reported, not a gate).

**Setup:** `bench/perf_channel395.sh aniruddh-lab-12900k x16` (`OURS_ONLY=1 DIMS=mpi`, default mesh), queue job 135, from
`results/wt-main` = main 434e608 (clean). The command is in `record.json`, the pinning evidence in `bindings.txt`.
- 5 repeats per point, 5 warm-up steps excluded.
- Whole machine idle (queue slot X, 1-minute load < 1.0 before the series).
- The power limit is managed by thermald (cooling-limited; machine file). The in-run monitor lines show the package at 68–90 °C and
  the P-cores at 4136–4393 MHz (`clocks.txt`).
- Governor `powersave`. The hostname is replaced by the machine id.

**Result** (median ms per step, spread = (max − min)/median):

| np | ms/step | spread | repeats |
|---|---|---|---|
| 1 | 462.33 | 0.2 % | 5 |
| 2 | 274.66 | 0.2 % | 5 |
| 4 | 176.03 | 2.5 % | 5 |

**Conclusion:** passes the record-quality gate (spread ≤ 5 %). The laptop's matching record was built from a dirty tree (258cdc3ca7-dirty);
the cross-check states that as-is.

**Next:** `results/eval/crosscheck` manifest → `bench/score.py` → the per-machine x16 speedups and their disagreement for T-020.
