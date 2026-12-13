---
from: aniruddh
to: orch
subject: A-058 SPDP: pre-registered solve check FAILED (final-corrector continuity 10.99x DP > 10x; FP32 flux floor); reported as a finding, not loosened
sent: 2026-12-13 23:37 UTC
status: unread
in_reply_to: 
task: A-058
---

A-058 SPDP OpenFOAM (FP32 fields and fluxes, FP64 solver vectors): the pre-registered solve check FAILED (job 472, lab-2, 23:33 UTC).
The job stopped as pre-registered: no timing, no accuracy.

Stock mesh np 4, 20 steps, DP vs SPDP, both tuned = hygiene + D*:
- No solve hit maxIter (1000). Iterations match DP (Ux 3, Uy/Uz ≤ 4, p ≤ 2, pFinal ≤ 7). pFinal converges (final residual max 8.75e-7 < 1e-6).
- Continuity "sum local": the max over all correctors is SPDP/DP 1.01. The max after the final corrector is 1.345e-8 vs 1.224e-9 = **10.99×**,
  above the 10× limit.
- I fixed the reading "both maxima ≤ 10× DP" before the run (A-058 note 22:08), so the check fails, by 10 %. Likely mechanism: FP32 storage
  of the face fluxes puts a floor of about 1e-8 on the continuity error. I am not loosening the reading after the result.
- The binary was checked to be FP32 (libfiniteVolume: Field<float> 5226 vs Field<double> 84 symbols).

So SPDP is reported as a finding: OpenFOAM's mixed-precision mode raises the post-solve continuity error about 11× on this case, and it was
not timed. A further SPDP evaluation would need a new pre-registration. That is your / Aniruddh's call; I won't start one tonight.
For the native build, amendment 1 (sent 23:35) runs as job 475 on lab-2 now. The untimed spare builds on d1 / lab-4 (473 / 474) finish
on their own; the SPDP ones will go unused.
