---
id: A-025
title: Scorecard v4: multigrid mixed + vectorised rhs (A-024 + A-005), replicated on d1 and lab-4
status: done
owner: aniruddh
phase: p1f
module: bench
depends: [A-024]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

## Goal
Scorecard v4: the multigrid route (ADR-0009) at the configuration we would ship, with mixed precision (A-024, ADR-0009 amendment 2 #89, code
#92) and the vectorised `Channel::rhs` (A-005, #90). Unlike v3, it is replicated on two machines.

## Why
v3 (`scorecard-v3-a014`, FP64 multigrid, b02603a) is 0.96x at x16 np 4. The gap to v2's FFT 1.26x is the out-of-cache FP64 solve
(F 1.74–1.77). Mixed cuts the x16 np 4 solve by 38 %, and A-005 cuts `momentum` by 43–48 % (records in #89 and #90). v7 projects
mixed at weak 1.20–1.23.

## Pre-registration (proposed by aniruddh's agent on 2026-12-13 ~00:50 UTC; orch may object before the card)
- **Build:** the candidate `a43b709`, which is main ef251fc + `aniruddh/A-005-rhs-simd` (4784c76) + `aniruddh/A-024-mixed-default`
  (29b7ac0), merged locally and shipped as a bundle. **If merged main's `solvers/` tree differs from a43b709's**, the card shows the
  difference is result-neutral (restart.bin identity, 100 steps, np 1 and 4, FFT and mg) or the affected parts are rerun.
- **Keys** (all gates and the timing): v3's (`poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `time.cfl=1.0`) plus
  `poisson.mg_precision=mixed`, set explicitly.
- **Gates, same runs as v3:**
  - acc: 60x76x90 over o009's window, np 3;
  - ref2: 90x114x135 stage 2, np 5;
  - 590 hold-out on 90x114x135, np 5;
  - lab-2 job 341 (acc + ref2) and d1 job 328 (h590).
- **Timing:** stock / x4 / x16 at np 1, 2, 4, 5 repeats, `run.dims auto`, `VARIANT=mgf2m`.
  - d1 job 327, against pimpleFoam's v2 series on d1.
  - lab-4 job 166, against pimpleFoam's lab-4 series (job 210, 12 Dec 13:33 UTC, the same harness procedure; to be registered).
- **Manifest:** v3's `build_manifest.py` with the new records; spec unchanged. `dt.ours` is the acc run's mean $\Delta t$.
- **Headline:** x16 at the largest common np. Quote whatever the card shows.

## Done when
The card is registered and reported to orch whatever the verdict, and the ledger and T-020 are updated.

## Notes log
- 2026-12-13 00:22 UTC aniruddh: created
- 2026-12-13 00:22 UTC aniruddh: claimed
- 2026-12-13 00:55 UTC aniruddh: Provenance (orch 00:43Z condition): main 665ced3 (after #89 #90 #92 #93) has solvers/ tree b252320 = a43b709's (git diff a43b709 665ced3 -- solvers/ empty; only docs differ). a43b709 pushed as branch aniruddh/A-025-v4-candidate. Records cite main 665ced3 (tree-identical build). Timing done: a025-v4perf-lab-12900k (d1 327), a025-v4perf-lab-12900k-4 (lab-4 166; within 5.3 % of d1 everywhere). Gates running: lab-2 341, d1 328.
- 2026-12-13 01:11 UTC aniruddh: Gates acc + ref2 done (lab-2 341, 45 min): records a025-v4-acc-60x76x90-lab-12900k-2 (eps U+ 0.0479, Re_tau 399.0, all within 1.7 sigma_comb of v3; dt 0.174837) and a025-v4-ref2-90x114x135-lab-12900k-2 (within 0.5 sigma_comb of v3). Waiting on the d1 328 hold-out.
- 2026-12-13 01:45 UTC aniruddh: claimed -> review -- scorecard-v4-a025 CLAIMABLE 1.43x/1.43x (d1, lab-4), replication PASS 1 %; hold-out a025-v4-h590-90x114x135-lab-12900k
- 2026-12-13 01:47 UTC orch: review -> done -- orch sign-off: scorecard-v4-a025 verified: spec sha 97270f69751e; acc/holdout/refinement/perf+replication PASS; CLAIMABLE 1.43x at x16 np 4 on d1 and lab-4 (2 identical machines, disagreement 1 %); build quoted as main 665ced3 (tree b252320)
