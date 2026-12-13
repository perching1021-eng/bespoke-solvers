---
id: A-049
title: Probe: division-free momentum stencils (momentum.reciprocal, opt-in): rhs is division-throughput-bound? momentum -50..-75 %, step -18..-26 % predicted
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** [fp32-state-fp64-accumulation](kb/techniques/fp32-state-fp64-accumulation.md), step 1 (A-046's roofline question), and a new card `division-free-stencils` to come. Shortlist "Desktop levers": cost per cell-step.

**Basis (desk, before any run):**
- `Channel::rhs` (channel_rhs.cpp) does **48 divisions per cell per stage**, by loop-invariant scalars: `/dx`, `/dz`, `/dy(j)`, `/h(j)`, `/h(j+1)`. That is 16 per component.
- The build has no `-ffast-math` or `-freciprocal-math`, so GCC keeps them as vdivpd.
- On the lab machines' Golden Cove cores, vdivpd ymm has a reciprocal throughput of about 8 cycles for 4 lanes, i.e. about 2 cycles per element.
- 48 × 2 = 96 cycles ≈ 19.6 ns per cell per stage at 4.9 GHz. A-005 measured 22.2 ns per cell per stage at every size, np 1 (`a005-rhs-split-lab-12900k-4`): "compute-bound", about 12 % of the FP64 FMA peak.
- So `momentum` is probably **division-throughput-bound**. The same holds on the target x86 cores (Sapphire Rapids vdivpd zmm ≈ 2 cycles per element; Zen 4 ≈ 1.25), so this is not a laptop specific.

**One change:** opt-in key `momentum.reciprocal` (default false). `rhs` is templated on it; with true, each division by a row-invariant scalar becomes a multiplication by its reciprocal, computed once per row (1/dx, 1/dz, 1/dy(j), 1/dy(j−1), 1/h(j), 1/h(j+1)).
- Rounding-level change: ≤ 1 ulp per operation.
- The default path is the same code (template instantiation `false`), so bitwise identical to main.

**Predicted:**
- `momentum` timer **−50 to −75 %** (22 → 6–11 ns per cell per stage).
- Step **−18 to −26 %** on C1 np 4 (`momentum` is 35 % of the v7 step; `a036-v7perf-lab-12900k-4`), i.e. headline cost factor **×1.22–1.35**.
- Probability 0.6 that `momentum` falls by ≥ 40 %.
- At scale (v10, weak 1e3, compute 63 % of ours' projected step): about +10–15 %, not projected tonight.

**Measurement (lab-4, idle, thermal precondition):**
- Build -Werror; ctest.
- Default vs main: `restart.bin` bitwise.
- `momentum.reciprocal` true vs false: max |Δu| after 40 steps, reported (rounding level expected, < 1e-12 relative).
- Timing: C1 base np 4, P-cores 0–3, 1505 steps, ABBA × 3; `momentum` and `step` medians.

**Accuracy:** three C1 base realisations with the key on (run.noise 0.30 / 0.29 / 0.31) against the R1–R5 ensemble, with A-044's rule unchanged (two-sided; |mean shift| > 2√(s²/3 + s²/5) on any of U+, u'+, v'+, w'+, uv+, Re_τ, or B.1 fails). Predicted: no shift, since the change is rounding-level.

**Kill:** `momentum` falls by < 25 % (ABBA ranges not overlapping required for any claim), or the accuracy rule fires.

**Adopt (as opt-in, for orch's review):** `momentum` ≥ 25 % lower and the accuracy rule passes. Making it the default is Aniruddh's decision, not tonight's.

**Lab priority:** after O-020 (D1, and D0 if it runs).

## Notes log
- 2026-12-13 16:03 UTC aniruddh: created
- 2026-12-13 16:03 UTC aniruddh: claimed
- 2026-12-13 16:25 UTC aniruddh: Queued 16:2x UTC on lab-4 as job 407 behind O-020 D0 (404); accuracy jobs 408-410 held until the timing passes the pre-registered 25 % bar.
- 2026-12-13 16:54 UTC aniruddh: Timing passed 16:49 (job 407): momentum -64.7 %, step -22.3 %. Accuracy 408 (d1), 409 (lab-2), 410 (lab-4) queued 16:50; 412 (d1) tests the 1e-10 diff hypothesis. Record a049-division-free-momentum.
- 2026-12-13 17:24 UTC aniruddh: claimed -> review -- PR #151 (opt-in); timing passed; gates judged by the v8 D1+recip candidate card
- 2026-12-13 18:27 UTC aniruddh: Accuracy n=3 SURVIVES (408/416/410 vs R1-R5, A-044's rule; B.1 3/3); record a049-division-free-momentum re-registered. Adopted opt-in (#151 merged by orch). Ready for done.
- 2026-12-13 18:43 UTC orch: review -> done -- orch sign-off: #151 merged opt-in; accuracy n=3 SURVIVES; used in the v8 candidate card
