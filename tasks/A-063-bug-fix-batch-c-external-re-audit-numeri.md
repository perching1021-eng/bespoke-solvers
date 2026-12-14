---
id: A-063
title: Bug-fix batch C (external re-audit): numerics-changing fixes C1 cfl, C2 WALE cutoff, C3 vvFace j=0; verify, PRE-REGISTER, then fix; re-gate D1 v9 keys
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
- 2026-12-14 12:40 UTC aniruddh: verified C1/C2/C3 (desk, results/a063/), pre-registration msg to orch ~12:45 UTC; waiting on C1a definition confirmation; C2/C3 code next
- 2026-12-14 12:52 UTC aniruddh: job 529 ok (fail-before m3-cfl + outputs; dt prediction exact); gate jobs 530-532 queued on lab-4
