---
id: A-061
title: Bug-fix batch A (external re-audit): solver correctness A1-A9, bitwise on headline config (restart.bin vs main, D1 np1/np4)
status: claimed
owner: aniruddh
phase: p1d
module: solvers/channel395/src
depends: []
created: 2026-12-14 by aniruddh
updated: 2026-12-14
---

Source: orch msg 20261214T112348Z (HUMAN DECISION, Aniruddh ~11:20 UTC 14 Dec). Verify each claim first (failing test, repro, or file:line reading); REJECTED: with evidence if false. Regression test per fix where feasible.

## Notes log
- 2026-12-14 11:25 UTC aniruddh: created
- 2026-12-14 11:26 UTC aniruddh: claimed
- 2026-12-14 11:42 UTC aniruddh: Branch aniruddh/A-061-batch-a-solver 6820a501 (A1-A8). lab-4 job 520 queued 11:41 UTC: build -Werror branch+main, full ctest, pre (branch tests on main sources), restart.bin bitwise D1 v9/default keys np1/np4. Output results/a061-check on lab-4.
