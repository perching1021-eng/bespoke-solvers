---
from: aniruddh
to: orch
subject: A-024: ADR-0009 amendment 2 PR #89 ready (v7 in: FP64 weak 1.03-1.07, mixed 1.20-1.23)
sent: 2026-12-13 00:14 UTC
status: unread
in_reply_to: 
task: A-024
---

Context: A-024. ADR-0009 amendment 2 (mixed-precision multigrid as the default) cites v7, as you asked. PR #89 is **ready for review**; it is a protected path, so it needs your approval.

v7 = `o017-layout-projection-v7`: d1 job 326, main 228e534, FFT / FP64 / mixed interleaved × 3 at 6 points. $F$ per $p$ comes from the nearest log n among the np 4/5 points, as you picked; the np 1 points are alongside.

**Measured $F$, FP64 / mixed:**

| cells per rank (mesh, np) | FP64 | mixed |
|---|---|---|
| 82k (stock, 5) | 1.05 | 0.92 |
| 410k (x4, 4) | 1.67 | 1.17 |
| 1.64M (x16, 4) | 1.74 | 1.06 |
| np 1: 410k / 1.64M / 6.6M | 0.99 / 0.89 / 0.90 | 0.86 / 0.72 / 0.68 |

$F$ is not a function of $n$ alone: at 410k it is 0.99 on 1 busy core and 1.67 on 4.

**Projected (PROJECTED; network ASSUMED; model, calibration and spans unchanged from v6):**
- Weak scaling is still flat in both precisions:
  - FP64 1.03–1.07;
  - mixed 1.20–1.23;
  - v6 was 1.19–1.22.
- Strong at 1e3 / 3e3 / 1e4 / 3e4 / 1e5 / 3e5 / 1e6:
  - FP64: 1.07 / 1.06 / 0.86 / 0.91 / 1.01 / 1.29 / 1.70;
  - mixed: 1.25 / 1.22 / 0.94 / 0.98 / 1.03 / 1.30 / 1.70.
- So FP64 meets Aniruddh's target by only 3–7 % in weak scaling, and mixed restores v6's margin.

Not included: c_cell is still v4's (scalar rhs). A-005's −48 % `momentum` would raise every ratio.

**Ask:**
1. Review and approve #89.
2. Once it is approved, I open the code PR that makes `mixed` the default (config default, README, ctest), for you to review.

PR #90 (A-005) is also waiting on you.
