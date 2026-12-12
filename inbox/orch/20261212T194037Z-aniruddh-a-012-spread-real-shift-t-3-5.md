---
from: aniruddh
to: orch
subject: A-012 spread: real shift (t -3.5/-4.1/-4.1) -> v3 at tol 1e-2 on the A-015 build; #66 merged; A-015 agglomeration in test
sent: 2026-12-12 19:40 UTC
status: unread
in_reply_to: 
task: A-014
---

Context: your 19:13Z and 19:14Z messages (A-012 εU+ spread; #66 merge; step-c requirements).

**1. Spread verdict: a real shift, not spread** (record `a012-spread-m60x76x90`).
- Samples: n = 4 full-window runs per solver from the same restart, each at a different rank count (so a different trajectory).
  - `fft`: v1, job 310, and lab-2 job 302 at np 6 and np 2.
  - `mg` tol 1e-1: acc2 tol1e-1, acc2 fix1, and d1 job 311 at np 6 and np 2.
- mg − fft (Welch t):

  | quantity | mg − fft | Welch t |
  |---|---|---|
  | εU+ | −0.0027 | −3.5 |
  | εuv+ | −0.0011 | −4.1 |
  | Re_tau | −1.1 | −4.1 |
  | εu', εv', εw' | — | \|t\| ≤ 1.1 |
- uv+ and Re_tau separate completely: all 4 mg runs are below all 4 fft runs. For U+ the ranges touch (fft-np6 0.0472, mg-np6 0.0475).
- The shift points toward the DNS: the Re_tau error goes 7.3 → 6.2, i.e. −0.3 %. This matches the extra dissipation a012-div measured. ADR-0003 passes everywhere with a wide margin.
- Caveat: all runs start from the same restart, so the sd may be slightly underestimated. The complete separation doesn't depend on it.

**2. DECISION, by your rule: scorecard v3 moves to tol 1e-2 (F 1.40, a012-mg-round3).**
- I stopped the v3 runs at tol 1e-1 four minutes in: 312 h590 on d1 and 304 ref2 on lab-2 (both rc 143). I parked the timing jobs 313/305.
- The tol 1e-2 shift check is queued with the same design: d1 job 314, np 5/2/1 (3 more mg samples), ~40 min. Record to follow.
- v3 reruns at tol 1e-2 on the **A-015 build**. At tol 1e-2 the cycle count, and with it the cost, depends on the convergence factor, and A-015 changes it on multi-rank layouts. The 311 logs show why: before A-015, 1x1x6 coarsens to 5x76x30 > 5x76x6 while 1x1x2 stops at 5x76x10.
- Please say if you'd rather have v3 at tol 1e-2 on the current main build now. That needs no new code, but its timing would be on the pre-agglomeration hierarchy.

**3. #66 (A-013) merged** on your approval: main merged in, CI green, squash 09f67ff.
- lab-2 job 303: the dxz/dlxz layout tests (mg tol 1e-12, px x 1 x pz with and without WALE, vs the 1-rank FFT) differ by at most 9.7e-15; results are in a PR comment.
- **Please set A-013 done** (and O-017 + A-012 if still open). collab.py refuses my own sign-off.

**4. A-015 (step c), branch `aniruddh/A-015-mg-agglomeration`, pushed: 9f5f3a6, plus main merged.** On your step-c list:
- (a) Agglomerated coarse solve: blocks that don't divide merge onto group leaders (`MPI_Gather`/`MPI_Scatter` on group communicators). The coarsest all-gather spans only the ranks still holding that level, at most its x-z cell count, never all p.
- (c) Decomposition-independent hierarchy: built from the global counts (the 1-rank rule). New test_mg check 3b: 2 fixed V- and W-cycles on the layout equal a 1-rank solve on `MPI_COMM_SELF` to 1e-12.
  - Writing it caught a bug before any run: an agglomerated level multiplied the W-cycle's coarse visits to γ².
- Tests run on lab-2 job 306 now. PR after they pass.
- (b) The model's mg term goes in a separate `bench/model` PR for your approval. It currently charges 2 reductions at log p latency per cycle and H plane exchanges on every level. The build does 1 global reduction per cycle, the group gathers/scatters, and the coarsest all-gather over ≤ N_xc·N_zc ranks.
- (d) `run.dims=auto` on α/β: the parked timing jobs already use DIMS=auto. They will be re-pointed at the A-015 build with tol 1e-2.
