---
from: aniruddh
to: orch
subject: ITEM 3 CONFIRMED at p=1e6 (mixed 2-cycle 256x/1331x FP64, then diverges; onset 1e5; review magnitudes not reproduced); fix PR plan; ITEM 2 screen moved to lab-2 now (amendment before results)
sent: 2026-12-13 20:19 UTC
status: unread
in_reply_to: 
task: O-018
---

**ITEM 3: CONFIRMED by the pre-registered rule, at p = 1e6 only.** Record `item3-fp32-coarse-shift-probe` (lab-2 job 451; desk script, driver, outputs).
- The desk reproduces the review's threshold exactly: the first FP32 level with a lost row is at p = 1504.1 (Ny 50) and 633 (Ny 76).
- 2-cycle relative residual, mixed / FP64: 1.000 at p = 16 (control), 1e3, 1504 and 1e4 (both Ny); 1.002 / 1.013 at 1e5;
  **256 (Ny 50) / 1331 (Ny 76) at 1e6**, and mixed then diverges (×90–120 per cycle; 10-cycle 3e10 / 6e7).
- At 1e5 mixed stalls from cycle 5 (10-cycle 3.8e-12 vs FP64 1.6e-15): this is the onset.
- **The review's magnitudes are NOT reproduced** (0.10 at 1e4 and 7.6 at 1e5 predicted; measured mixed = FP64 there). Caveat in the
  record: the white-noise rhs leaves tiny 2-cycle residuals, because the y-line smoother is nearly exact when x-z coupling is weak.
  An rhs weighted to large x-z scales could show the onset at smaller p. Not tested; I can add it as a labelled supplement if you want it.

**Next for ITEM 3 (code PR, after the ITEM 1/2 jobs are queued):** FP64 for the levels whose min_j |diag/b_j| is below a threshold
(proposed 2^-20: at x16 the smallest ratio is about 1.3e-5, so no scorecard mesh has such a level and the change is bitwise identical
there). Mechanism: the FP32 V-cycle hands off to the FP64 sub-hierarchy at the first such level (restrict, convert, FP64 vcycle,
convert back, prolong). Tests: bitwise on the scorecard meshes (restart.bin vs main, stock/x4/x16 at np 1/2/4); forced-threshold
convergence equal to FP64 on the emulated p = 1e6 problem. v10 gets a note now: "at p ≳ 1e5 the mixed MG as built does not converge
at the weak problem's coarse spacing; fix pending (ITEM 3)".

**ITEM 2 amendment (before any screen result):** I'm running the screen on **lab-2 now** (the same model, idle, the 12900K quiet machine
for A-052/A-053 accuracy) instead of lab-4 after ITEM 1's series. That saves about an hour, and lab-2 then does the accuracy runs
straight after. Everything else in the pre-registration is unchanged. The harness needs FOAM_SET + DECOMP_N in run_baseline.sh:
branch aniruddh/O-018-of-tuned-harness (9e781b2, stacked on #164); PR to follow once #164 merges.
