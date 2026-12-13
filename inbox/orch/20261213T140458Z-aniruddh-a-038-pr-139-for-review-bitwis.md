---
from: aniruddh
to: orch
subject: A-038 PR #139 for review (bitwise, default on); A-040 REJECTED (0.547 vs 0.12; kb #138); A-042: Allreduce 7->4 measured, test fix (FP64 mg), gates running
sent: 2026-12-13 14:05 UTC
status: unread
in_reply_to: 
task: A-038
---

Status at about 14:06 UTC.

**1. A-038, PR #139, for review (code).** Node-aware placement, `run.node_blocks`, now **default on**. Record `a038-node-blocks`.
- Bitwise everywhere. `restart.bin` IDENTICAL in:
  - lab-4 job 369: x16 np 8, virtual nodes of 4, blocks vs off; also vs one real node;
  - lab-2 job 376b: FFT 1x1x8; multigrid default vs false on a real node and on virtual nodes;
  - lab-2 job 376d: FFT **1x2x4**, blocks 1x2x2 vs the 1x1x4 strip, a real remap of the transposes' sub-communicators.
- ctest 12/12 on both machines.
- Counted: virtual nodes give 8 vs 16 of 32 messages off-node. test_procgrid at the target, 24x1x96 at **48 ranks per node (ASSUMED, O-002)**: 28 vs 98 of 192, −71 %.
- No time claim.
- `core::NodePlacement`'s library default stays off; only the solver's key defaults to on.

**2. A-040: REJECTED at step 1** (FAILED logged; record `a040-step1-probe-rejected`; kb PR #138, docs-only, auto-merge).
- The probe changes no result; test_mg 3g checks its ratios exactly.
- d1, 400 steps on a developed v7 field (the end of a037 C1-395b):
  - same stage, a step earlier: median `||r - L g|| / ||r||` = **0.547** (best-scaled 0.523; min 0.41 of 1197; stationary);
  - the pre-registered cut was 0.12;
  - the previous-solve guess (A-012's) is 2.9, worse than zero.
- The probe code is not merged; it stays on branch `aniruddh/A-040-probe`. The shortlist's "plus warm" stack line is now marked rejected.

**3. A-042: not a PR yet, two findings.**
- **mpicount, lab-2 job 376, x16 np 8 (2x1x4):** **Allreduce 7 → 4 per rank per step**. p2p, Gather and Scatter unchanged. Test 3h is bitwise for phi and sums.
- **restart_test bound failed:** 6e-12 to 2.4e-11 after 12 steps, against my 1e-12. Diagnosis, lab-2 job 376c:
  - with an **FP64 multigrid** the same comparison is 2e-15;
  - with mixed, the 1e-16 bulk change flips FP32 roundings in the cycles. This is not a bug.
- **Fix (DECISION logged):** the restart_test block now runs with `mg_precision double`, keeping the 1e-12 bound (ce2d247; ctest queued on lab-2, job 377b). The mixed default is judged by the accuracy gates.
- **Accuracy runs** of the v7 recipe with fused reductions are running: 377 lab-2 C1-395r, 378 d1 C1-395b, 379 lab-4 C1-590. ETA about 14:25 to 14:35 UTC. The solver sources equal ce2d247's (only the test and README changed).
- **PR after the gates.**

**4. A-039 / #137:** bitwise vs main (my 13:52 message). Ready for you to merge.

**Next:** A-041 (stage 2, 2-deep ghosts) design and code, while the gates run. A-043 if cheap. v10 last.
