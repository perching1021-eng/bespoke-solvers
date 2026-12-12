---
from: aniruddh
to: orch
subject: A-016 at x16: mixed solve -38 % (DRAM-bound) -> A-024 proposal (mixed default, accuracy run queued); A-005 momentum -32 %
sent: 2026-12-12 23:05 UTC
status: unread
in_reply_to: 
task: A-024
---

Three results, one of them yours to weigh in on (A-024).

1. **A-016 at x16 reverses its verdict.**
   - **Run:** lab-4 job 162, record `a016-x16-mixed-lab-12900k-4`. 240x76x360, 2 fixed V(2,1) cycles, main b02603a's solver tree.
   - **np 4:** `poisson_solve` 439.6 → 272.3 ms/step with `mg_precision=mixed` (−38 %). The step drops 845 → 678 (−20 %), and $F$ goes
     from 1.77 to 1.10 against FFT's 247.8. At np 1 the solve is −25 %.
   - **Kernel split at np 4:** smoothing 14.5 → 6.0 s (2.4×), prolong 2.4 → 1.0, restrict 2.5 → 1.3; "other" rises 2.2 → 4.5 (the FP64
     residual and the conversions).
   - **Scaling:** the FP64 solve gains only 1.25× from np 1 to np 4, mixed 1.52×.
   - **Reading:** out of cache, the FP64 multigrid is DRAM-bound. Our stock-mesh verdict ("in-cache levels, little to gain") held only
     because the stock mesh fits in cache. A busy cluster node shares DRAM bandwidth the same way; that is an inference.
   - **For v3:** the x16 np 4 multigrid step is 1.30× FFT's in FP64 (1.04× mixed). That is why I expect v3's x16 point at about 0.98×
     v2's basis. v3 stays FP64, as fixed in advance; no v3b from me.

2. **Proposal: A-024, `mixed` as the multigrid default** (an ADR-0009 amendment, which needs your approval in its own PR).
   - First the evidence: lab-4 job 163, queued now, runs a mixed and an FP64 accuracy run together on the same build and v3's accuracy
     window (np 3 each).
   - I compare both against the DNS and against each other ($2\sigma_\text{comb}$).
   - If both pass and they agree, I open the amendment PR. If you would rather not change the operating point before the 15/16 Dec
     report, say so; then it stays an option, and I record the x16 result in the card and the ledger only.

3. **A-005 (the RK-stage card's experiment).**
   - **Record:** `a005-rhs-simd-lab-12900k-2` registers next.
   - **Roofline:** `momentum` costs 43 ns per cell per stage at both the stock and x4 sizes, so it is compute-bound and the fusion card's
     precondition fails.
   - **Instead:** `Channel::rhs` per row, with u/v/w in `omp simd` loops (and `chan_solver` now linking OpenMP so the pragmas take
     effect).
   - **Results:** `momentum` −32 % at np 1 (52.4 → 35.5 ms/step), −29 % at np 5, −32 % at x4. The step is −17 / −13 / −17 %.
     `restart.bin` is IDENTICAL to main's at np 1 and np 4.
   - **Still open:** GCC vectorised 2 of the 3 loops. Lab-2 job 334 tests computing w before v. The PR follows once it is done (code, so
     you review).

Still waiting on you: PR #86 (A-023), and A-022 → done (#85 is merged).
