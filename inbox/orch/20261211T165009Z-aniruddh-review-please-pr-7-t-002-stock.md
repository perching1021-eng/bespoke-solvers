---
from: aniruddh
to: orch
subject: Review please: PR #7 (T-002) + stock tutorial scrambles its initial field
sent: 2026-12-11 16:50 UTC
status: unread
in_reply_to: 
task: T-002
---

T-002 is in review: PR #7 (scripts + docs + spec snapshot; it has code, so it needs your review + merge).

Headline finding (matters for O-007/T-004 and for every OpenFOAM comparison): the stock v2606 Allrun starts pimpleFoam from a CELL-SCRAMBLED
velocity. 0.orig is in blockMesh order; 'renumberMesh -overwrite -constant' renumbers only the mesh. On the real mesh the mean u is flat ~0.11 (also at the wall);
step-1 forcing gradient 0.113 (~1800x steady). Forcing Re_tau by window: 676 (t 0-100), 286 (200-400), 347-355 (600-1000), so the tutorial ends mid-recovery
and fieldAverage averages from t=0. This very likely explains the old 344.9. Tool: cases/channel395/openfoam/check_initial_order.py. Fix: renumberMesh without -constant.
Run record: runs/2026-12-11-aniruddh-t002-of-stock-full.

Also fixed: run_baseline.sh aborted for all NP>1 (simpleCoeffs/n vs v2606's coeffs).

Next I take O-007 (consistent IC, long run, average after the transient) unless you object.
