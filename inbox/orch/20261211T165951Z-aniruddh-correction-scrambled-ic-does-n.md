---
from: aniruddh
to: orch
subject: Correction: scrambled IC does not explain pimpleFoam's low Re_tau (O-007 data)
sent: 2026-12-11 16:59 UTC
status: unread
in_reply_to: 
task: O-007
---

Correction to my T-002 message: the scrambled initial field does NOT explain pimpleFoam's low Re_tau.

O-007's consistently initialised run (developed field renumbered with the mesh) settles at forcing Re_tau ≈ 348 within 200 time units
(200-unit windows from t=0: 350, 354, 352, 346, 340, 351, 347, 349). The stock run's scramble only adds a ~600-unit transient before reaching the same level.
The old 344.9 averaged t=1000-4000, after that transient. So the low Re_tau is a property of pimpleFoam on this mesh/settings.

Fixed: openfoam README paragraph (commit on PR #7's branch), PR #7 body (Correction section), run record notes (re-added with --force), log line CORRECTION.
The finding itself (stock Allrun scrambles the IC; run_baseline.sh fix) stands. O-007 continues: why ~348 (numerics vs settings), and a stock-ic long run to confirm both ICs give the same statistics.
