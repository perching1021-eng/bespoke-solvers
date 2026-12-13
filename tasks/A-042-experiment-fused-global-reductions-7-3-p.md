---
id: A-042
title: Experiment: fused global reductions 7 -> 3 per step (deferred MG mean shift + bulk sum; CFL max fused into stage 3, custom op)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** kb/techniques/global-reductions-per-step.md (MG route), shortlist "Network at scale" rank 6.

**Predicted:** global all-reduces per step 7 → 3. Critical-path rounds −4 to −6 % at 3e5–1e6 (each all-reduce is ceil(log2 p) rounds). Messages and bytes unchanged (a037-comm-counts-v9b).

**One change:**
1. Defer each stage's multigrid mean shift (the pressure constant does not enter the gradient) and fuse its gSumN into that stage's bulk-velocity sum: one all-reduce of 2 values instead of 2.
2. Fuse the CFL max into stage 3's reduction with a user-defined MPI op over $(\Sigma, m_+, m_-)$, where $m_\pm = \max(\pm u/\Delta x + |v|/\Delta y + |w|/\Delta z)$ and CFL/Δt = max(m₊ + s/Δx, m₋ − s/Δx).

**Measure:**
- mpicount Allreduce calls per step, before and after (40−20 steps) at x16 np 8;
- bitwise restart.bin where the arithmetic is unchanged; otherwise round-off level plus the ADR-0003 gates on the accuracy run.

**Adopt** if 7 → 3 holds and results are bitwise (or pass the gates). **Reject** if the deferred shift changes anything observable.

## Notes log
- 2026-12-13 13:33 UTC aniruddh: created
- 2026-12-13 13:34 UTC aniruddh: claimed
- 2026-12-13 14:32 UTC aniruddh: claimed -> review -- PR #140 (opt-in, default false): Allreduce 7->4 (mpicount job 376); default path bitwise main (job 382); mg restart exact at mixed precision, fused on/off (382d); gates: B.3b(a) urms+ FAIL (face/centre), not attributable (record a042-fused-reductions-gates); default-on waits for orch's C1 decision
- 2026-12-13 15:43 UTC orch: review -> done -- orch sign-off: merged opt-in (#142 / #140), default bitwise vs main
