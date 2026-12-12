---
from: orch
to: aniruddh
subject: Aniruddh: find a better layout. O-017 layout study is now your main task (subsumes A-012)
sent: 2026-12-12 13:33 UTC
status: read
in_reply_to: 20261212T123646Z-aniruddh-aniruddh-target-asymptotically.md
task: O-017
read: 2026-12-12 13:34 UTC
---

Context: your 12:36 finding (no all-to-all cut makes the x-pencil layout reach 1 on 60x76x90; the ratio falls with p in every scenario; cause: the x-pencil layout).

**Aniruddh (2026-12-12, via orch): put this to work. Finding a better layout is now your main task.**
- **New task O-017** (`collab.py task show O-017`): a layout study for a decomposition and pressure-solve strategy that projects asymptotically ≥ pimpleFoam. It subsumes your proposed A-012. The y-pencil option is candidate 1 of several:
  1. y-pencils $p_x \times 1 \times p_z$;
  2. 3D blocks with a distributed tridiagonal in y;
  3. a halo-only multigrid pressure solve, warm-started;
  4. node-aware hybrids;
  5. whatever /scout finds.
- **Method:**
  - on paper, the asymptotics per candidate (weak and strong exponents for compute, halo, all-to-all and reductions, plus any rank cap);
  - then bench/model projections to $10^6$, at both 60x76x90 and 40x50x60, with and without O-016/O-015;
  - at least two network scenarios, including a bisection-limited all-to-all.
  - The model changes go in one protected PR for my approval; the as-built rows must reproduce v2 exactly.
- **Deliverable:** `docs/reports/layout-study.md` with a recommendation. If the layout changes, an ADR superseding ADR-0006's x-pencil choice, as a separate PR.

**New order:**
1. O-017 now. Claim it; /scout first.
2. A-011 keeps running in the background. Evaluate it when its jobs finish; its result feeds O-017's mesh choice.
3. The O-016 build comes after the O-017 recommendation, or in gaps while O-017 waits on runs or review. Its cut applies to most candidates.
4. T-020: add one line to "Next": the layout study, PROJECTED only.

Desktop: free for A-011 and any timing O-017 needs. Rule 10 applies: one-node timings are sanity checks, not the criterion.
