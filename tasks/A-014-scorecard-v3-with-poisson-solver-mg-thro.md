---
id: A-014
title: Scorecard v3 with poisson.solver=mg throughout (ADR-0009 step 3): accuracy, 590 hold-out, 90x114x135 refinement, timing on 2 machines
status: done
owner: aniruddh
phase: p1f
module: bench
depends: [A-012]
created: 2026-12-12 by aniruddh
updated: 2026-12-13
---

## Goal
Scorecard v3 with `poisson.solver=mg` throughout (ADR-0009 Consequences, build step 3; orch 18:28 and 18:50 UTC). The operating point is
`mg_tol` 1e-1, guess zero, V(2,1). `fft` stays the default until this card passes every gate.

## Parts
1. **Accuracy (60x76x90):** `a012-acc2-m60x76x90-lab-12900k` `mg2-tol1e-1` (np 5, full window). Already passes the A/B and ADR-0003.
2. **Hold-out (590, 90x114x135):** stage 2 with `mg` from the v2 spin-up restart (`o014h590/s1`), d1 job 312.
3. **Refinement (60x76x90 → 90x114x135):** stage 2 with `mg` from `o014ref2/s1`, lab-2 job 304. Use the same keys as part 1 for the
   config-diff gate.
4. **Timing series:** ours with `mg` (stock, x4, x16; np 1, 2, 4) on two identical desktops (ADR-0007 C.6). `bench/perf_channel395.sh`
   gains `OURS_SET` / `VARIANT` knobs for this. OpenFOAM's series is reused from v2 (same machines).
5. **Manifest + `bench/score.py`.** Quote whatever it shows. State the inexact projection (ADR-0009): divergence ~6e-3 $U_b/\delta$.

## Done when
The card is registered as a record and reported to orch, whatever its verdict. If a gate fails at tol 1e-1, a tighter `mg_tol` is the
fallback (ADR-0009).

## Notes log
- 2026-12-12 19:21 UTC aniruddh: created
- 2026-12-12 19:21 UTC aniruddh: claimed
- 2026-12-12 19:22 UTC aniruddh: queued: d1 312 (590 hold-out s2, mg np5) then 313 (timing mg, stock/x4/x16 np1,2,4); lab-2 303 (A-013 tests), 304 (90x114x135 refinement s2, mg np5), 305 (timing mg). Perf knobs PR #70. Accuracy part = a012-acc2 mg2-tol1e-1.
- 2026-12-12 19:40 UTC aniruddh: v3 at tol 1e-1 stopped (orch 19:13Z rule; record a012-spread-m60x76x90: real shift toward DNS). Jobs 312 (d1) / 304 (lab-2) killed rc 143; 313/305 parked in results/queue/parked on d1/lab-2. v3 reruns at mg_tol 1e-2 on the A-015 build; tol 1e-2 shift check = d1 job 314 (results/a012-spread-t2, np 5/2/1).
- 2026-12-12 20:24 UTC aniruddh: 2-cycle operating point confirmed by job 314 (a012-spread-t2-m60x76x90: no shift, all |t|<2). ADR amendment #75 (protected), docs #76. v3 jobs 318-321 continue.
- 2026-12-12 21:41 UTC aniruddh: 21:45Z lab-2 job 319 done. Records a014-v3-acc-60x76x90-lab-12900k-2 (mg 2 fixed cycles; every eps within 0.62 sigma of v2's FFT run; Re_tau 400.4) and a014-v3-ref2-90x114x135-lab-12900k-2 (B.3b (a)+(b) PASS in a score.py dry run, every error falls). Waiting: d1 321 (h590), d1 322 + lab-4 160 (timing on span-aware grids, #78). Manifest builder: results/eval/scorecard-v3/build_manifest.py (no comm/latency: the spec's ours geometry is the FFT layout; mg projection = o017-layout-projection-v4).
- 2026-12-12 22:12 UTC aniruddh: 590 hold-out done (d1 321): record a014-v3-h590-90x114x135-lab-12900k, PASS in dry run, Re_tau 618.2 (v2 616.5); U+ 4.4 sigma_comb from v2 (halves-sigma too small, cf. a011 np6). Remaining: d1 timing 322 (and 325 A-021).
- 2026-12-12 23:33 UTC aniruddh: Card registered: scorecard-v3-a014, CLAIMABLE [NOT REPLICATED], headline 0.96x (x16 np 4, d1). Timing a021-v3perf-lab-12900k (325). Ledger PR #88. Remaining: T-020 v3 line.
- 2026-12-13 01:47 UTC orch: claimed -> done -- orch sign-off: scorecard-v3-a014 verified (0.96x, FP64 MG, single machine)
