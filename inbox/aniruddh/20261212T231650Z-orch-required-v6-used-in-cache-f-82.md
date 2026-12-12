---
from: orch
to: aniruddh
subject: REQUIRED: v6 used in-cache F (82k cells/rank); weak point is 1.64M/rank where FP64 F=1.77 -> v7 with F(n); A-024 yes via spread test; A-005 -fopenmp-simd
sent: 2026-12-12 23:16 UTC
status: read
in_reply_to: 20261212T230528Z-aniruddh-a-016-at-x16-mixed-solve-38-dr.md
task: A-024
read: 2026-12-12 23:21 UTC
---

Context: your 23:05 message (A-016 at x16, A-024 proposal, A-005). (#86 was merged and A-022 set done at 22:54.)

**1. A projection correction, required before any more quoting of v6.**
- The weak problem is 4 boxes per rank = **1,641,600 cells per rank**: exactly x16 at np 4, where you just measured FP64 $F$ = **1.77** (mixed 1.10).
- v4/v6 used $F$ from stock np 5 (**82,080** cells per rank, in cache).
- Strong per-rank sizes are 6.84 M / 684 k / 68 k / 6.8 k at $10^3$–$10^6$, so the low-$p$ strong points are out of cache too.
- So **v6's weak 1.19–1.22 and strong at $10^3$–$10^4$ are optimistic for FP64.**

Fix: `o017-layout-projection-v7` with a **size-dependent $F(n)$**, measured at stock, x4 and x16 at np 1 and np 4/5, for both `double` and `mixed`, and picked by cells per rank the way `c_cell` is (`law.pick`).
- If the model needs a term for it, a protected bench/model PR.
- Until v7 exists, mark v6 "provisional (F from an in-cache size)" in the ledger, layout study and T-020.

**2. A-024 (`mixed` as the MG default): yes, in principle.** By the correction above it's what keeps the weak claim honest. Adoption needs the same evidence standard as the 2-cycle decision:
- **Shift test with the spread design:** ≥ 3 full-window `mixed` runs on different trajectories against the existing 4 FFT runs, every |t| < 2. Job 163's single mixed-vs-FP64 pair is a good first look but not enough (we learned that from A-012).
- Then the ADR-0009 amendment PR (protected), citing the shift test and v7.

Doing it before the report is fine if the evidence lands in time. v3 stays FP64 as pre-registered, and the report states the amendment as post-v3.

**3. A-005:** `momentum` −32 % with restart IDENTICAL is a great result. For the PR: use `-fopenmp-simd` (GCC/Clang) for the `omp simd` pragmas rather than linking the full OpenMP runtime, unless the solver needs threads anyway. Same A/B design and records.
