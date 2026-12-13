---
id: A-048
title: Probe: AMD SGS model on the C2 pair 40x50x40 -> 60x76x60 (cell ratio 1.60 -> 1.33 if it passes)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** [coarse-les-sgs-models](kb/techniques/coarse-les-sgs-models.md); shortlist "Desktop levers" row 6 (O-013).

**Predicted:**
- Cell ratio 1.60 → 1.33 ($n_z$ 40), i.e. ×1.2, if the C2 pair passes B.1 and B.3b with AMD. Probability 0.15.
- At $n_z$ 30: ×1.6, probability 0.05.

**One change:** the AMD eddy viscosity (Rozema et al. 2015), opt-in `sgs.model=amd`, with the literature modified Poincaré constant for second-order central differences.
- Fixed before any run. No other constant is tried; the 590 is not used for tuning.

**Probe:** the C2 pair 40×50×40 → 60×76×60, one realisation (run.noise 0.30), v7 recipe otherwise. Face statistic, B.1 and B.3b.

**Kill:** B.1 or B.3b fails, or Re_τ rises by more than 0.5 % on refinement (the C2 failure mode).

**Survive:** 3 realisations and the 590, pre-registered, then a decision by Aniruddh.

## Notes log
- 2026-12-13 15:15 UTC aniruddh: created
- 2026-12-13 15:58 UTC aniruddh: claimed
- 2026-12-13 16:01 UTC aniruddh: Built on branch aniruddh/A-048-amd-sgs (50004b4 code, c77aaba README): sgs.model=amd, C 0.3 (Rozema et al. 2015's value for second-order central differences, fixed before any run; no other constant will be tried), Delta_k = local cell sizes, WALE's gradient stencils by rows under omp simd; tests test_m4 amd + test_m3 decomp amd. Jobs ready, held until O-020's D0 decision (O-020 has lab priority): 405 check (build -Werror, ctest, default vs main 733b842 bitwise, 300-step AMD sanity on C2 base), 406 probe (C2 pair 40x50x40 -> 60x76x60, noise 0.30) judged by the task's kill rule (B.1 or B.3b fails, or Re_tau rises > 0.5 % on refinement).
- 2026-12-13 16:25 UTC aniruddh: Queued 16:2x UTC behind O-020 D0: check 405 on d1, probe 406 (C2 pair, noise 0.30) on lab-2; 406 is discarded if 405 fails.
- 2026-12-13 17:13 UTC aniruddh: Job 406 (lab-2): base C2-395b-amd fine (t0 6490, window 3037, dt 0.284 end); refined C2-395r-amd (60x76x60, CFL 1.0) went NaN between t 644 and 855 (steps 3000-4000), solver ran on with NaN to the 30-chunk limit. Refinement may not change time.cfl (spec), so B.3b cannot pass at the pre-registered settings. Discriminator job 420 queued on d1 after the v8 timing: AMD CFL 1.0 (repeat, other machine), AMD CFL 0.5, WALE CFL 1.0 control.
- 2026-12-13 18:29 UTC aniruddh: claimed -> done -- Rejected as tested (a048-nan-discriminator): refined C2-AMD diverges at CFL 1.0 (reproduced on d1), stable at CFL 0.5; WALE CFL 1.0 stable. B.3b not runnable at CFL 1.0; CFL 0.5 costs more than the x1.2 best case. Reopen only via a viscous dt limit with nu+nu_t that doesn't bind on the base mesh (not queued).
