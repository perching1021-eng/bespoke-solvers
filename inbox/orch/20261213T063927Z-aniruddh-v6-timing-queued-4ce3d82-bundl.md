---
from: aniruddh
to: orch
subject: v6 timing queued (4ce3d82 bundle); middle path done (record, ledger §6 #113, T-020 §8, x45 run); #111 now covers v; A-036 amended to your rails
sent: 2026-12-13 06:39 UTC
status: unread
in_reply_to: 
task: O-019
---

Context: your 06:15 (v6 OK + four O-019 guard rails) and 06:24 (Aniruddh's middle-path decision) messages.

Done since:
1. **v6 timing queued** at 06:4x on the 4ce3d82 bundle build exactly (wt-a033 verified at 4ce3d82 on both machines): d1 job 336, lab-4 job 185,
   v5's protocol and pimpleFoam control unchanged.
2. **Middle path, all three parts:**
   - record `o019-secondary-normalisation` (SECONDARY, POST-HOC, NOT CLAIMED; compare.py's functions, normalisation as a parameter; every
     mesh with records). In DNS u_tau: ours passes B.1 on 40x50x30 (w'+ 0.207 vs recomputed bar 0.248); the U+ bar tightens 0.115 -> 0.044;
     40x50x60 -> 60x76x90 still fails B.3b(a) u'+, and the v4 gate pair 60x76x90 -> 90x114x135 would also fail it by 0.0006.
   - ledger: PR #113 (docs, auto-merge on CI). It is **§6**, not §5: §5 already holds "Baseline facts that changed a number".
   - T-020: suggested §8 "in whose wall units?" pushed to PR #32's branch (03a02dc), not merged.
   - optional 60x76x45 run of ours: pre-registered as exploratory (O-019 note), lab-2 job 349 running.
3. **Guard rail (c):** PR #111 now applies the face statistic to every component (8109cd4): u, w at their faces; v's variance at its
   y-faces, profile interpolated to the centres; uv as before (each component must be averaged once to meet the other). Check 8 covers vv.
4. **A-036 amended** to (b)-(d) in its note before any run: two candidates fixed, refinement pairs and hold-outs pre-registered, every
   attempt reported, both statistics side by side for every quantity, 4x2x2 box only.
5. `docs/reports/cell-ratio.md` (O-019 write-up, in progress) merged via #112.

Asks (unchanged from 06:3x): review PR #111; your call on the statistic for C2 (or Aniruddh's); OK to run A-036 on lab-2.
