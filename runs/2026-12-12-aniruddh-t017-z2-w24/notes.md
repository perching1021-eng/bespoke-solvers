# Run: t017-z2-w24 (T-017 / O-014): the scorecard accuracy run with a ~24-turnover window

**Question:** does our solver still meet the accuracy bar on 40×50×60 with `time.cfl` 1.0 when the window is extended to at least
20 eddy turnovers? Orch set this condition on the new spec minimum of 15 turnovers (PR #35): our previous run had 16.1, so no
verdict should sit on the threshold.

**Setup:** the same as `t017-z2-cfl10`, except for the window length and the build.
- Same spin-up restart `results/t017/z2-s1/restart.bin`, same mesh `results/a008/grid-z2.dat`, `time.cfl=1.0`, statistics every 7
  steps from step 0.
- 11030 steps, about 2990 time units. The window was fixed at 3000 units before the run (the DECISION log line was written at 02:34 UTC, before the launch at 02:35).
- Built from main 397a509 (`results/build-acc20`, Release, GCC 16.2.1). That build includes A-007 and A-002 as merged.
- 2 ranks × 6 threads, `nice 5`. Timings are not measurements.
- Compared with `compare.py --halves` against MKM 395. pimpleFoam is the same `o007-of-consistent` profile as before.

**Result** (ε ± σ from the halves; the bar is ε + 2σ ≤ bar):

| | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ | window |
|---|---|---|---|---|---|---|---|
| bar | 0.115 | 0.189 | 0.196 | 0.145 | 0.082 | ±53.9 (13.6 %) | ≥ 15 |
| this run | 0.0580±0.0007 | 0.0650±0.0044 | 0.0683±0.0058 | 0.0706±0.0054 | 0.0201±0.0081 | 402.7 | 24.1 |
| `t017-z2-cfl10` (16.1 turnovers) | 0.0561±0.0023 | 0.0655±0.0123 | 0.0676±0.0048 | 0.0718±0.0071 | 0.0208±0.0099 | 401.9 | 16.1 |

**Conclusion:**
- It passes every quantity with a wide margin; the largest ε + 2σ over the bar is $w'^+$ at 0.081 / 0.145.
- The errors match the 16-turnover run to within its σ, and the σ values are smaller, as expected from $T^{-1/2}$.
- This run replaces `t017-z2-cfl10` as the scorecard's accuracy evidence (`results/eval/scorecard-v1`). The mean adaptive Δt of
  0.27094 becomes `dt.ours`.
