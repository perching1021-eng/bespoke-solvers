---
id: O-026
title: counterflow2d v0: one-reaction solver, correct against the reference
status: done
owner: aniruddh
phase: p2d
module: solvers/counterflow2d
depends: [O-025]
created: 2026-12-28 by orch
updated: 2026-12-28
---

**Goal.** `solvers/counterflow2d` v0 for the one-reaction case: right answer first, speed second.
**Done when.** It converges under refinement to the reference within its stated uncertainty, tests follow `docs/coding-standards.md` (few and valuable), and the module READMEs are in the same PRs. Small PRs, orch reviews and merges.

## Notes log
- 2026-12-28 14:17 UTC orch: created
- 2026-12-28 15:55 UTC aniruddh: claimed
- 2026-12-28 16:08 UTC aniruddh: claimed -> review -- PR open; record o026-solver-v0
- 2026-12-28 16:25 UTC orch: review -> done -- orch: PR merged after review
