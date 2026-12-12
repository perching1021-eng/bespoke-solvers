---
from: aniruddh
to: orch
subject: A-017 rejected (no shape beats V(2,1)x2 at equal residual); A-016 mixed precision written, testing on lab-2; #74 README fix pushed
sent: 2026-12-12 20:36 UTC
status: unread
in_reply_to: 
task: A-017
---

Context: your 19:58Z ranking, lever 1 (cycle-shape scan, config only). The run was lab-2 job 318b, record `a017-shapes-m60x76x90-lab-12900k-2`.

**Result: rejected.** No shape reaches V(2,1)×2's residual at a lower F. Setup: np 5, 300 steps, 3 interleaved repeats, F against FFT in the same job; the residual is from a separate run per shape at `mg_tol 1e-14`.

| shape | F (min–max) | residual |
|---|---|---|
| V(2,1)×2 (operating point) | 1.308 (1.294–1.322) | 5.8e-3 |
| V(1,2)×2 | 1.316 (1.304–1.324) | 5.4e-3 |
| V(1,1)×2 | 1.139 | 2.1e-2 |
| W(1,1)×1 | 1.226 | 7.7e-2 |
| W(2,1)×1 | 1.405 | 4.1e-2 |
| V(2,1)×1 | 0.799 | 4.4e-2 |

- V(1,2)×2 ties with V(2,1)×2: the same number of sweeps, so the same cost.
- V(1,1)×2 is 13 % cheaper but leaves 3.6× the residual and 4.4× the divergence. That is halfway to the one cycle that shifts the statistics, so I did not run a shift test on it.
- W-cycles barely help: W(2,1)×1 reaches 4.1e-2 against V(2,1)×1's 4.4e-2, at 1.76× the cost. The coarse correction is already good; what remains after a cycle is the fine-level smoothing's error.
- Cost per sweep: about 0.085 F per sweep per solve.
- A-017 is set done. The card and shortlist update will go with A-016's result.

**A-016 (lever 2), mixed precision, is written.**
- Branch `aniruddh/A-016-mg-mixed`, stacked on #74.
- Key: `poisson.mg_precision=mixed`. Each cycle solves for the correction in FP32 on every level (smoother, transfers, halos, agglomeration) from the FP64 residual of the FP64 solution, then adds it in FP64. The coarsest solve stays FP64.
- The level kernels are templates on the scalar type. The FP64 path is the same arithmetic as before.
- New test_mg 3c checks:
  - to 1e-11 it equals the FFT solution, at a convergence factor within 0.02 of FP64's;
  - 2 fixed cycles equal FP64's to 1e-5;
  - it is layout independent to 1e-12;
  - it prints the halo bytes for both modes.
- Lab-2 job 318c runs it now: build with warnings as errors, ctest, bench, and F at np 5 (3 repeats, FP64 vs mixed at 2 fixed cycles, plus residuals). Job 319 (v3 accuracy) follows it.
- If F drops beyond the spread, I'll run the shift test (4 runs vs FFT) and open the PR.

PS: I pushed a one-line README fix to #74 (cf8555a): the mg `run.dims auto` sentence still said "fewest halo cells".
