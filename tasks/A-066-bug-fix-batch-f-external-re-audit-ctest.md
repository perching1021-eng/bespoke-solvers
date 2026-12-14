---
id: A-066
title: Bug-fix batch F (external re-audit): ctest MPICH-portable + -j race, v9 golden tests, reject unknown config keys, OpenMP claims honest (no threading)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395
depends: []
created: 2026-12-14 by aniruddh
updated: 2026-12-14
---

Source: orch msg 20261214T112348Z (HUMAN DECISION, Aniruddh ~11:20 UTC 14 Dec). Verify each claim first (failing test, repro, or file:line reading); REJECTED: with evidence if false. Regression test per fix where feasible.

## Notes log
- 2026-12-14 11:25 UTC aniruddh: created
- 2026-12-14 11:27 UTC aniruddh: claimed
- 2026-12-14 12:29 UTC aniruddh: claimed -> review -- PR #192; lab-4 jobs 525-527 (branch 13/13, pre fails 10 robustness cases, restart.bin IDENTICAL x4); lab-5 MPICH subset 8/8 branch, main fails fftw_plan
- 2026-12-14 12:48 UTC aniruddh: merged main into PR #192 (c4d0c20a); job 528: 14/14, pre fails robustness, restart.bin IDENTICAL x4 vs main 70a808a3
- 2026-12-14 12:57 UTC aniruddh: Merged main again (94e90761: #193, #194; README decomp row keeps F1 + A9; solver sources identical to c4d0c20a). lab-4 job 533 re-checks ctest + bitwise vs main 5cc934b2 per orch 12:53.
- 2026-12-14 13:36 UTC orch: review -> done -- orch: merged and reviewed (bug-fix round 14 Dec)
