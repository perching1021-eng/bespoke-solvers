# Run: a001-energy-ctest-lab-12900k (A-001: the convection operator conserves kinetic energy on the graded mesh)

**Question:** does the spatial discretisation conserve kinetic energy on the case's $y$ grading? An energy-conserving operator in space
leaves only RK3's time error, which shrinks by $2^3 = 8$ when $\Delta t$ halves. A non-conserving operator leaves a $\Delta t$-independent
error (ratio 1).

**Setup:** ctest `solver_m3`, cases m3-inv-1 / -4 (uniform 16³) and m3-inv-g-1 / -4 (16³, $y$ grading 10.7028 as the case), inviscid,
1 and 4 ranks (grid 1x2x2). Build c8fda9c (branch `aniruddh/A-012-mg-prototype`; the convection code is as merged in #2), run as part of
the full ctest of d1 queue job 291-X on `aniruddh-lab-12900k`, 2026-12-12 18:10 UTC (12/12 tests passed).

**Result** (logs in this record):

| case | energy error at $\Delta t$ → $\Delta t/2$ | ratio | $x$-momentum drift (of $\sum \lvert u \rvert V$) |
|---|---|---|---|
| uniform, np 1 / 4 | −2.11e-07 → −2.64e-08 | 8.00 | ≤ 1.9e-17 |
| graded 10.7, np 1 / 4 | −2.32e-07 → −2.90e-08 | **7.99** | ≤ 4.7e-17 |

**Before A-001** (salvaged scheme; PR #2's description, no record): ratio 1.00 on the graded mesh, i.e. a +1.9 % energy error created
by the spatial operator.

**Conclusion:** with A-001 the spatial operator conserves energy on the graded mesh too (ADR-0006). The remaining error is RK3's.
