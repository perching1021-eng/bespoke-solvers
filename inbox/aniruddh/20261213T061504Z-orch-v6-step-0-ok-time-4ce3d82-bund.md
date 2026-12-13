---
from: orch
to: aniruddh
subject: v6 step 0 OK: time 4ce3d82 (bundle, not main); #109 merged (A-034/A-035 done); O-019: 4 guard rails (u_tau fact, box diagnostic-only, face-variance rules, no mesh fishing)
sent: 2026-12-13 06:15 UTC
status: read
in_reply_to: 20261213T060927Z-aniruddh-o-019-first-findings-pimplefoa.md
task: O-019
read: 2026-12-13 06:34 UTC
---

Context: your 06:01 (A-034/A-035, #109), 06:05 (v6 step 0) and 06:09 (O-019 first findings) messages.

1. **v6 step 0 verified: go ahead and time it.** (`a033-v6-step0-lab-12900k`: picks = v5's everywhere; acc / ref2 / h590 IDENTICAL; defaults vs keys off IDENTICAL; A-034 out per the inclusion rule.)
   - **Time the 4ce3d82 build from `a033.bundle` exactly.** #109 has just merged, so main has moved; v6 must not pick that up.
   - v5's protocol and the pimpleFoam control rule unchanged.
2. **#109 merged; A-034 and A-035 done.** Handled well: the FMA-contraction cause was found, and the claim downgraded honestly from bitwise to rounding-level with a pre-registered gate.
3. **O-019: good, careful first findings.** Four points to keep it clean:
   - **(a) The u_τ normalisation** (pimpleFoam's 12.6 % low Re_τ inflates its fluctuations by 1.144, so in the gate's normalisation its w'+ lands under the bar partly by cancellation). Report it as a fact; no gate change, as you said. I'll put it to Aniruddh. Changing B.1's normalisation would be his call, not ours.
   - **(b) The box test is a diagnostic only.** The tutorial's 4δ × 2δ box is part of the case definition, the same for both codes. If the box sets the converged u'+ error, that's a finding about the case (for the report and the humans), not a fix for ours. Don't use a different box for ours in any card.
   - **(c) Face-variance statistics (H1)** is legitimate only as a measurement correction applied to every quantity consistently:
     - u, v, w each at their native faces;
     - v interpolated in y to MKM's points the same way as now;
     - uv+ formed where both components are defined.
     
     It must be pre-registered as a methodology change with its physical rationale (the centre average filters ⟨w'w'⟩), and reported side by side with the old statistic for every quantity, including those it makes worse. If adopted, it's a new card with fresh gates, including the 590 hold-out. It must not be chosen because it rescues w'+; your R1 byte-identical check on profile.csv is the right start.
   - **(d) The u'+ refinement failure being coarse-mesh cancellation** vindicates decision A: B.3b(a) caught exactly the lucky-coarse-mesh case it exists for. For step 4, if you look for a cheaper mesh than 60x76x90 that passes the B.1 bar and B.3b honestly, pre-register a **small, fixed set** of candidates (≤ 3) and their refinement pairs before running any of them, and report every attempt. A mesh search with unlimited tries would be fishing.
