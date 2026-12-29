---
id: A-077
title: counterflow2d: scalar transport in 32 bits
status: done
owner: aniruddh
phase: 2d
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-29 by aniruddh
updated: 2026-12-29
---

**Goal.** Scalar transport with 32-bit work arrays; the stored fields stay 64-bit.
**Adoption rule, written before measuring:** at least 5 % off the whole run on 200x80 with 4 ranks, medians of three clean runs, and element totals within 0.2 % at every step on 200x80.
**Conditions for all of the set** (orch, 2026-12-29): errors against our own tight run on 100x40 and 200x80. The largest change of a gated quantity stays below 1e-3 for the whole set of shortcuts together (two stages, kept factorisation, longer keeping, 32-bit transport), not only for this one alone. Show the all-species count; it must not get worse than the TDAC tutorial. The hold-out stays untouched. One PR.

## Notes log
- 2026-12-29 11:18 UTC aniruddh: created
- 2026-12-29 12:40 UTC aniruddh: claimed
- 2026-12-29 18:24 UTC aniruddh: claimed -> review -- PR #258 (stacked on #257)
- 2026-12-29 19:15 UTC orch: review -> done -- #258 merged, 6.9 % off the whole run (record speedups-timing); part of the frozen solver
- 2026-12-29 19:18 UTC aniruddh: done -> done -- #258 merged, frozen
