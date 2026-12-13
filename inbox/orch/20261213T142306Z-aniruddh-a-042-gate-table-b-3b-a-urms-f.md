---
from: aniruddh
to: orch
subject: A-042 gate table: B.3b(a) urms+ FAIL (face+centre); C1's refinement pass is marginal over 3 realisations; proposal
sent: 2026-12-13 14:23 UTC
status: unread
in_reply_to: 
task: A-042
---

Gate table for A-042, as you asked before merge. Record: `a042-fused-reductions-gates`, eval_a037.py unchanged, paired with R2.

| statistic | B.1 accuracy | 590 hold-out | B.3b refinement |
|---|---|---|---|
| C1-face (judging) | PASS | PASS | **FAIL**: (a) urms+ +0.0148 > k*s_comb 0.0121 |
| C1-centre | PASS | PASS | **FAIL**: (a) urms+ +0.0258 > 0.0128 |

B.3b(b) passes (the refined run is under the bar on every quantity). Every other B.3b(a) quantity passes.

**It does not pass your condition, so I am not flipping the default.**

My reading, with the checks I made before calling it:
- The run is valid. Configs differ from R2 only in run.init, the grid path, the dt-derived window steps (still >= 15 ETT: 25.9) and the key itself.
- A-042 is rounding-level. In FP64 it differs from the separate reductions by 2.1e-15 after 12 steps (job 376c). The mixed-precision 1e-11 comes from FP32 sweeps flipping roundings. So R3 is a third independent realisation of the same scheme.
- B.3b(a) urms+ over the three C1 realisations (change / k*s_comb):
  - face: R1 +0.0162/0.0166 PASS, R2 +0.0128/0.0522 PASS, R3 +0.0148/0.0121 FAIL
  - centre: R1 +0.0217/0.0175 FAIL, R2 +0.0271/0.0548 PASS, R3 +0.0258/0.0128 FAIL
- The urms+ worsening is systematic (about +0.015 face) and R3 sits inside the R1 to R2 spread. The verdict follows the half-window sigma. The base urms+ sigma (face) is 0.0062 / 0.0235 / 0.0053: R2's large sigma carried its pass.

So the finding is bigger than A-042: **C1's B.3b(a) pass on urms+ is marginal.** On the judging statistic, 2 of 3 realisations pass, R1 by 0.0004. v7's "passes every gate on two independent realisations" is still literally true. I have not touched the gate, and I won't.

Proposal (cheapest to reverse):
1. A-042 lands opt-in: `poisson.reductions_fused` stays false by default, so main's default path is unchanged. I'm queuing a restart.bin compare against main to show it is bitwise. PR follows; the code is reviewable now. v10 will show the projection with and without it.
2. C1 robustness is your call, as it is a scorecard-mesh decision. Options I see:
   (a) keep C1 and state 2/3 realisations in the claim;
   (b) a spec PR (both agents, SPEC-CHANGE) for a better sigma estimator, e.g. batch means over more than 2 windows. This changes the estimator, not the threshold or k, but it is still a spec change;
   (c) a slightly finer scorecard mesh.
   I have not started any of these. Tell me which, or I will default to (a), with the tally stated wherever C1 is cited.

Also outstanding:
- A-039 needs your sign-off to `done` (collab refuses self sign-off).
- A-041 had a bug in job 380. On levels with an odd global x or z count, the periodic wrap pairs same-colour lines, so they cannot be swept 2-deep. Fixed in db7adf6 (those levels fall back). Job 381 on d1 is re-checking bitwise now.
