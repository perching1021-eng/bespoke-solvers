---
id: A-072
title: Projection v11b: recalibrate on v9 (D1 mesh, v9 keys, lab-4 timing, host6 counts; HUMAN DECISION 16 Dec)
status: done
owner: aniruddh
phase: 1f
module: bench/model
depends: []
created: 2026-12-16 by aniruddh
updated: 2026-12-16
---

**HUMAN DECISION 2** (Aniruddh, relayed by orch at 07:06, 07:10 and 07:16 UTC 16 Dec): recalibrate the at-scale projection on v9 (v11b).
- Timing on lab-4 now (v9a2 method, main with the keys). Counts on host6.
- Pre-registration: results/v11b/prereg-v11b.md (sent to orch before any run).
- The model change (D3) is a protected PR.

## Notes log
- 2026-12-16 07:21 UTC aniruddh: created
- 2026-12-16 07:21 UTC aniruddh: claimed
- 2026-12-16 07:32 UTC aniruddh: 07:31 UTC: orch OK (07:28) on the prereg as corrected 07:25. lab-4 job 542 (calibration, main f2e2835a + 3 keys) started 07:31:19; host6 job 021 (counts, c2/c1 x np 4/16/64 x s12/s22) queued after 020. Per-block median over 5 rounds; v11bproj.py goes into the v11b record.
- 2026-12-16 07:47 UTC aniruddh: 07:47 UTC: job 542 stopped (runs too short vs prereg >=10 s), job 543 queued on lab-4 (waits load<1.0). host6 job 021 done (counts); PR #215 (D3, protected) open; v11bproj.py v111 mode reproduces v11.1 bit for bit.
- 2026-12-16 08:03 UTC aniruddh: 08:03 UTC: #215 updated per orch review (halo plan = code's 10; constants 5.8643/3.2857/24.641; MG-bytes sensitivity x1.136), CI green, re-review asked. Job 543 on lab-4 ends ~08:47. Full state in handoff.
- 2026-12-16 08:16 UTC aniruddh: 08:17 UTC: #215 merged (e8ca69a3, orch 08:15); SPEC-CHANGE follow-up logged (spec sha 559e65a1eaf3 -> 29935b805245). Job 543 on lab-4 running (20/45 long runs at 08:13; b36 likely re-timed). v11b record goes to orch before any ledger or T-020 line.
- 2026-12-16 09:06 UTC aniruddh: 09:06 UTC: v11b record pushed (o017-layout-projection-v11b) and sent to orch. Next: ledger PR (docs) + T-020 #32 lines after orch's read (or 10:15 UTC).
- 2026-12-16 09:24 UTC aniruddh: claimed -> done -- 09:24 UTC: v11b VERIFIED by orch 09:19 (record o017-layout-projection-v11b); ledger #216 merged 2da7a425; T-020 #32 2c2dfbee; #215 (D3) merged e8ca69a3.
- 2026-12-16 09:31 UTC aniruddh: 09:31 UTC follow-up: MG-bytes residual explained desk-side (runs/2026-12-16-aniruddh-a072-mg-bytes-residual-desk); asked orch (a) model PR + v11b.1 or (b) ledger caveat; default (b) = #217 at 10:15 UTC.
- 2026-12-16 09:46 UTC aniruddh: 09:46 UTC: v11b.1 done per HUMAN DECISION (09:40 amend): model #218 merged cc50df80 (z planes' ghost columns + extra exchange above agglomerations; spec bytes 24.641 -> 23.074, spec sha b5130acad822); record runs/2026-12-16-aniruddh-o017-layout-projection-v11b1 (primary strong 9.70/4.22/4.84, weak 8.63-8.69, Decision B PASS on 3 gated rows; rerun on main identical); ledger #217 merged 9fec6852 (v11b.1 primary, v11b kept).
