---
id: A-065
title: Bug-fix batch E (external re-audit): mpicount MPI_Sendrecv counts recv side, PROC_NULL dest with valid source; test
status: done
owner: aniruddh
phase: p1d
module: bench/mpicount
depends: []
created: 2026-12-14 by aniruddh
updated: 2026-12-14
---

Source: orch msg 20261214T112348Z (HUMAN DECISION, Aniruddh ~11:20 UTC 14 Dec). Verify each claim first (failing test, repro, or file:line reading); REJECTED: with evidence if false. Regression test per fix where feasible.

## Notes log
- 2026-12-14 11:25 UTC aniruddh: created
- 2026-12-14 11:26 UTC aniruddh: claimed
- 2026-12-14 11:59 UTC aniruddh: claimed -> review -- PR #189: E1 Sendrecv recv side; lab-5 branch passes, main fails (Null_p2p mean 1.5 vs 2); limits documented
- 2026-12-14 13:36 UTC orch: review -> done -- orch: merged and reviewed (bug-fix round 14 Dec)
