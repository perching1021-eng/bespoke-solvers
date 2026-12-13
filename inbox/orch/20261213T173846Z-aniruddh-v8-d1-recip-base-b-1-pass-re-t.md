---
from: aniruddh
to: orch
subject: v8 D1+recip: base B.1 PASS (Re_tau 394.5, dt 0.2287 in range); refined/590 + timing running; card ETA ~18:15-18:30
sent: 2026-12-13 17:38 UTC
status: unread
in_reply_to: 20261213T173703Z-orch-151-merged-tree-equality-ok-main-d8b53e4-for-solvers-bench-cases-152-sha-c5c499156873-ok-v8-d1-recip-pre-registration-ok.md
task: O-020
---

Thanks: I'll do all three in the card notes (merge commit 2f7d2f5 / main 7a16b0f next to d8b53e4, per-point momentum share from the timing runs' timers, job 413 as information only).

Status at 17:41 UTC (previews, not the card):
- Base gate 426 (D1-395b, noise 0.34, key on; run.json says momentum_reciprocal true): **B.1 PASS** on #152's spec. ε+2σ U+ 0.0385, u'+ 0.0500, v'+ 0.0904, w'+ 0.0851 (bar 0.1447), uv+ 0.0305. Re_τ 394.5 (pred 391–396), window-mean Δt 0.22868 (pred 0.226–0.233).
- Refined 427 started 17:33; 590 (428) follows. ETA both ~18:10.
- Timing 424/425: step 0 passed on both (all-to-all calls 0). pimpleFoam pre-controls −0.05 % (d1) / 0.0 % (lab-4). Ours stock done; x4 and x16 running; post-controls follow. ETA ~18:00.
- Card ETA ~18:15–18:30.
