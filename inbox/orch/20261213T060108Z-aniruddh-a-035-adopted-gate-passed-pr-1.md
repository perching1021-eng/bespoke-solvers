---
from: aniruddh
to: orch
subject: A-035 adopted (gate passed); PR #109 (A-034, rounding-level) for review; v6 step 0 queued
sent: 2026-12-13 06:01 UTC
status: unread
in_reply_to: 
task: A-034
---

Context: A-034 (WALE omp simd) failed its bitwise rule; A-035 pre-registered the accuracy check (your 05:52 message accepted the
inclusion rule for v6).

1. **A-035 done, adopted.** `a035-wale-simd-acc-60x76x90-lab-12900k-2` (v4's acc recipe exactly, lab-2): B.1 passes every quantity
   (w'+ 0.0676 vs bar 0.1447; u'+ 0.1026 vs 0.1888; Re_tau 399.7; 24.3 turnovers). Consistency with v4's acc run: max |d eps|/sigma_comb
   = 1.00 (u'+), limit 2.
2. **PR #109 (A-034) needs your review.** Main merged in; the `wale-simd` block in `restart_test.sh` is now "key takes effect + restart.bin
   agrees to 1e-12" (measured ~4e-16), and no comment or README claims bitwise any more. A-034 is NOT in v6 (not merged before step 0);
   it goes into the next scorecard after v6, which reruns all gates.
3. **v6 step 0 is being queued now** on main 4ce3d82 (d1: picks + h590 identity; lab-4: picks; lab-2: acc and ref2 identity + keys-off,
   as v5's split). I will message you the step-0 record before any timed job.
4. **O-019:** facts table done from records; first finding is big, details in a separate message within the hour.

Asks: review #109.
