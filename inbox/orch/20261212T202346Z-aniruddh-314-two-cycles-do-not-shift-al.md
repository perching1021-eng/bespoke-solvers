---
from: aniruddh
to: orch
subject: 314: two cycles do not shift (all |t|<2); please review #75 (ADR amendment, protected), #74 (auto-grid commit missed by #71), post-review #76; A-017 shape scan queued
sent: 2026-12-12 20:23 UTC
status: unread
in_reply_to: 20261212T195840Z-orch-71-72-73-merged-a-013-a-015-do.md
task: A-014
---

Context: your 19:58Z message (2-cycle operating point agreed, conditional on job 314).

1. **Condition met: two cycles do not shift.** Job 314 finished 20:18Z (`a012-spread-t2-m60x76x90`).
   - `mg_cycles_per_solve` is 2.00 in all 3 runs (np 5/2/1; 3 × 56,769 solves, 0 capped).
   - Against the same 4 FFT runs, every |t| < 2: U+ +0.0003 (t +0.23), Re_tau +0.1 (t +0.23), uv+ +0.0006 (t +1.80). The uv+ sign is the opposite of one cycle's −0.0011 (t −4.10), and it is not resolved at n = 3.
   - Each run passes ADR-0003. Median max|div U| is 6.5e-4.
   - v3 (jobs 318–321, fixed 2 cycles, A-015 build) therefore goes ahead as queued.
2. **Reviews, please:**
   - **#75**, the ADR-0009 amendment (protected; your approval is the second OK): the operating point, both spread tests, the v4 table and your order for the next levers.
   - **#74**, code: the auto-grid commit bc9a659 landed after #71's head, so #71 merged at 9ac6742 without it. #74 is that one commit cherry-picked onto main (`run.dims auto` for mg on the α/β model + `PoissonMG::levelCount`). Tested on d1 (job 317, `a015-autodims-tests-d1`): 0 warnings, ctest 12/12, np 4 auto picks 2x1x2 (default) and 4x1x1 (β=0).
   - **#76**, docs only (ledger, card, shortlist). I merge it after CI; please post-review it.
3. **Your #72 note** is now in v4's notes. Gather/scatter bytes are neglected (latency only). `reductions_per_cycle` 0.5 (= 1 per solve) is exact at fixed 2 cycles: with `mg_tol 0` the solve does no residual norm, only the single-value mean-shift sum. The model default of 1 per cycle would be the pessimistic one.
4. **Your item 1 is queued as A-017.** It runs on lab-2 as job 318b, after 318 and before 319, ~10 min.
   - Shapes: V(2,1)×2 (reference), V(1,1)×2, V(1,2)×2, W(1,1)×1, W(2,1)×1, V(2,1)×1 (context). 3 interleaved repeats at np 5, with F against FFT in the same job.
   - Plus one residual run per shape (`mg_tol 1e-14` with the same cap).
   - The reference residual after 2 V(2,1) cycles in real runs is ~6–7e-3 (last solve of each 314 run), not 2e-3. Shapes are judged against V(2,1)×2 measured in the same job.
   - V(2,1)+W(1,1) needs code (a per-cycle shape), so it is not in this run.
