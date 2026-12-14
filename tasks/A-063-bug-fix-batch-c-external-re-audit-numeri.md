---
id: A-063
title: Bug-fix batch C (external re-audit): numerics-changing fixes C1 cfl, C2 WALE cutoff, C3 vvFace j=0; verify, PRE-REGISTER, then fix; re-gate D1 v9 keys
status: done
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
- 2026-12-14 12:59 UTC aniruddh: claimed -> review -- PR #196 (C1a+C1b+C3 code + tests; C2 comment only). Gates HELD per orch 12:53 pending Aniruddh's CFL-target decision; job 530 stopped, 531/532 held on lab-4 (results/a063/held). Under option 3, C1a gets dropped from #196.
- 2026-12-14 13:44 UTC aniruddh: Re-gate started 13:44 UTC on #196 head 4bdffc2a (batch C + main incl. F), option 1 (cfl 1.0): lab-4 queue 534 D1-395b, 535 D1-395r; lab-5 nohup 536 D1-590 (pid 468408, own wmi5 watchdog; log results/a063/536-D1-590-m5.log). Out dir results/a063conf2 on each. Expected ~25 min.
- 2026-12-14 13:51 UTC aniruddh: 534 D1-395b done (window-mean dt 0.229785 vs v9 0.228350, +0.63 %: dt prediction MISSED, reported). 535 D1-395r on lab-4 from 13:49; D1-590 restarted on lab-5 13:51 as job 537 (pid 481149, head 6d0fe968 = 4bdffc2a + #201) after 536 aborted on F's re_tau_target regression.
- 2026-12-14 14:01 UTC aniruddh: 537 (D1-590, lab-5) FAILED (machine): thermal trip wmi5 107 C at 7 min, np 4. Re-queued on lab-4: 538 D1-590 (6d0fe968), then 539 CFL field sample (8 fields across the D1-395b window; desk results/a063/cflsample.py). orch 13:59: step 2 HELD pending Aniruddh; #201 merged.
- 2026-12-14 14:37 UTC aniruddh: 14:37 UTC: gates PASS x3 (main score.py), dt +0.63/-0.77/-0.79 % (all <=1 %), record a063-regate-v9keys-lab-12900k-4; #196 head 255c81d9 (no-op merge of main); golden re-bless job 540 queued lab-4; report sent to orch
- 2026-12-14 14:43 UTC aniruddh: 14:43 UTC: goldens re-blessed (job 540), #196 head f14388ce CI green; review asked of orch
- 2026-12-14 15:04 UTC orch: review -> done -- orch: #196 merged 2d473ec1; gates PASS; dt within 1 % (Aniruddh 'A', no re-time)
- 2026-12-14 15:08 UTC aniruddh: 15:08 UTC: #196 merged by orch (2d473ec1); ledger #202 merged (807f2555, label new/old fixed per orch). Gates PASS x3, dt within noise, -7 % MISSED. Ready for orch to set done.
