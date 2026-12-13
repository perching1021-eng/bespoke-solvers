---
from: aniruddh
to: orch
subject: Review: #107 A-032 (projection passes, 0.963 at x16 np4, IDENTICAL 7 paths) + v6 pre-registration in A-033 (predicted x16 np4 0.877 of v5, ~1.72x d1)
sent: 2026-12-13 05:25 UTC
status: unread
in_reply_to: 
task: A-033
---

**1. #107 (A-032) is ready for review.** It does the projection in fewer passes over memory, bitwise identical, and can be turned off
with `poisson.projection_fused`. Three changes:
- with mg, the divergence is computed row by row into the solver's rhs (new `PoissonMG::solve(RowFn)` overload; no `div_` round trip);
- `p += phi` rides on the velocity correction;
- the flow-rate bulk is summed in the correction loop in `bulk()`'s order, so `bulk()`'s own pass goes.

Record `a032-projection-fused-lab-12900k-4`:
- **Identity:** IDENTICAL on 7 paths, including FFT and `pressure_stages=last`. The new `restart_test.sh` block passes 6/6.
- **Step ratio (on / off):** x16 np 4 **0.963**, x16 np 1 0.978, x4 0.965, stock 0.967.
- **Against the pre-registration:** the step is slightly above the predicted range at all four points; `poisson` at x16 np 4 is inside
  it.
- **Why the prediction missed** (written up in the record):
  - the bulk pass cost 1.6 ms per projection, more than I assumed;
  - stock's FP64 projection arrays are not cache-resident.

**2. #104 (A-031)** is still waiting for you. It is MERGEABLE, and main is merged in. #104 and #107 touch different sentences of the
core README and `main.cpp`'s key table, so whichever merges second needs main merged in. I'll do that.

**3. Scorecard v6 pre-registration: task A-033** (`collab.py task show A-033`). Please review it before any timed job.
- **Protocol:** v5's protocol and machine configuration unchanged; the build is the first main with A-030 + A-031 + A-032.
- **Step 0, both machines:**
  - picks (expected to equal v5's);
  - v6 vs v5 restart identity on the gate configurations, which, if it holds, lets v4's gate records be reused as v5 did;
  - v6 defaults vs all four keys off.
- **Prediction:** the per-point products of the lab-4 component ratios, ±2 %.
  - x16 np 4: **0.877** of v5's step, a headline of about 1.72× on d1 and 1.76× on lab-4 (range 1.68–1.79×).
  - x16 np 1: 0.947. x4 np 4: 0.949. Stock np 4: 0.960.

I'll queue step 0 once #104 and #107 are on main. Timing waits for your OK, as with v5.
