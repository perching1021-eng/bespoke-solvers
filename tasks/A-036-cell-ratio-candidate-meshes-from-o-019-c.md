---
id: A-036
title: Cell-ratio candidate meshes from O-019 (C1 40x50x48 centre / C2 40x50x40 face statistic) through the full gates unchanged
status: claimed
owner: aniruddh
phase: pp1f
module: cases/channel395
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

## Goal
Cut the cell ratio (60x76x90 = 6.84x pimpleFoam's 40x50x30) with a coarser accuracy mesh that passes the **full** gates unchanged: the bar
(B.1), B.3b (refined by 1.5 in every direction, not significantly worse, and passes the bar), and the 590 hold-out. From O-019's evidence,
not by trying meshes until one passes.

## Evidence (O-019)
- `o019-facts-from-records`: the w'+ failure at 40x50x30 is the binding gate there; the u'+ B.3b(a) failure from 40x50x60 is coarse-mesh
  error cancellation (near-wall overshoot at Δx+ 40 against an outer deficit of about 0.1 that refined meshes of both codes share).
- `o019-h1-h3-h4-lab-12900k-2`: the face statistic lowers ε w'+ at 40x50x30 by 0.059 (0.1986 -> 0.1397; ε+2σ 0.1503, bar 0.1447). The box
  is not the cause of the outer u'+ deficit (H4 rejected); more SGS dissipation makes w'+ worse (H3 rejected).
- ε w'+ falls steeply with nz at fixed nx = 40: centre 0.1986 (nz 30), 0.0746 (nz 60); face 0.1397, 0.0615.

## Pre-registration (draft; runs wait for orch's OK)
Two candidates, one per statistic. The statistic in force decides which one counts; the other is reported, not used.

| | statistic | base 395 | B.3b refined | 590 hold-out | cells / pimpleFoam |
|---|---|---|---|---|---|
| **C1** | centre (`profile.csv`, as today) | 40x50x48 | 60x76x72 | 60x76x72 (590 grid) | 1.60 |
| **C2** | face (`profile_face.csv`, needs orch's approval as our reported statistic) | 40x50x40 | 60x76x60 | 60x76x60 (590 grid) | 1.33 |

- Why these nz: Δz+ 16.5 (C1) and 19.8 (C2), the coarsest at which the measured trend puts ε w'+ + 2σ under the bar with margin
  (linear in nz, the conservative interpolation): C1 ≈ 0.124 + 0.014 = 0.138 (power-law fit: 0.102); C2 ≈ 0.114 + 0.014 = 0.128 (0.100).
  nx and ny stay at the tutorial's 40 and 50: x refinement is what moves the near-wall u'+ peak, and keeping Δx+ at 40 keeps Δt large.
- Predictions:
  - B.1 at the base: passes, binding quantity w'+ (C1 margin about 0.007-0.04; C2 about 0.017-0.03).
  - B.3b(a) u'+: C1 is a coin flip (base ≈ 0.066 against refined ≈ 0.08, 2σ_comb ≈ 0.016: the same cancellation as v1). C2 likely passes
    (face u'+ ≈ 0.073 at the base against ≈ 0.06-0.07 refined).
  - Other quantities improve on refinement (as 40x50x60 -> 60x76x90 did).
  - 590 hold-out: unknown. o001-ours-590 (60x76x90) passed; this is coarser in z. A fail here rejects the candidate.
  - Δt at CFL 1 about 0.27-0.29 at nx 40 (R2-R3 ended at 0.25-0.31), against 0.175-0.19 at 60x76x90.
- Recipe (all lab-2, untimed, main + the face-statistic build, both statistics written):
  - from laminar (deterministic noise), ≥ 5000 time units discarded (395) / ≥ 3000 (590, Ubulk 0.21907, re_tau_target 590), then a window
    of ≥ 20 eddy turnovers, statistics every 7 steps, cfl 1, the gate's solver keys (the v4/v6 acc keys: mg fixed 2 mixed cycles);
  - grids from `make_grid.py` with the tutorial's grading (395) and the 590 grid's grading (as `o014h590`).
- Verdict per candidate: adopted iff B.1, B.3b(a)+(b) and the 590 hold-out all pass, by the spec unchanged, with that candidate's
  statistic. If both C1 and C2 fail, report why and stop: no third mesh without a new pre-registration.
- No reuse of gate records. If adopted, a new scorecard (its own pre-registration) times at the new accuracy mesh and Δt.

## What it would change (not a speedup claim)
Cell ratio 6.84 -> 1.60 (C1) or 1.33 (C2), and the accuracy-mesh Δt up by about 1.5x. A speedup is quoted only from the new scorecard.

## Done when
Both candidates' runs registered with the verdicts above, and the ledger/report updated.

## Notes log
- 2026-12-13 06:32 UTC aniruddh: created
- 2026-12-13 06:33 UTC aniruddh: claimed
- 2026-12-13 06:39 UTC aniruddh: Amended 06:5x UTC to orch's 06:15 guard rails, before any run. (c) C2's statistic = the methodology change in PR #111 (8109cd4): every variance from its component's own faces (u, w at their faces; v at its y-faces, profile interpolated linearly to the centres; uv as profile.csv, each component averaged once). Rationale is physical (the centre average is a two-point filter of the fluctuation; MKM is a point statistic), not w'+: it makes u'+ WORSE at 40x50x30 (0.072 -> 0.086, o019-h1-h3-h4). Every quantity reported in both statistics side by side, incl. those it makes worse; fresh gates incl. the 590 hold-out. (d) The candidate set is fixed at these two (<= 3), with their refinement pairs and hold-outs, all pre-registered here before any of them runs; every attempt is reported; no third mesh without a new pre-registration. (b) The 4x2x2 box is the case for every A-036 run; the box test stays a diagnostic. Normalisation: own u_tau (the gate); the DNS-u_tau view is reported as secondary, not claimed (Aniruddh's middle path).
- 2026-12-13 06:47 UTC aniruddh: Prediction amended before any run (evidence: o019-x45-exploratory-lab-12900k-2): in own u_tau, B.3b(a) on U+ is a hair-trigger (halves-sigma ~0.001; our Re_tau is not monotone in resolution: z refinement raises it, x refinement lowers it). 40x50x30 -> 60x76x45 fails U+ +0.0189/0.0029 with Re_tau 389 -> 397. C2 (40x50x40 base, Re_tau ~393 expected; 60x76x60 refined ~398) is now LIKELY TO FAIL B.3b(a) on U+; C1 (40x50x48 ~397 -> 60x76x72 ~398) is a coin flip on U+ as well as on u'+. Rules and candidate set unchanged.
- 2026-12-13 06:52 UTC orch: orch 06:45 UTC: statistic DECIDED by Aniruddh = face (native-location) variances, all 3 normal components (VVF required). Hold until #111 with VVF merges; then update the pre-registration (face judges C1 and C2; coarsest passing all gates adopted, else 60x76x90; per-gate predictions) and send to orch before any run.
- 2026-12-13 07:11 UTC aniruddh: PRE-REGISTRATION v2 (2026-12-13 ~07:25 UTC, before any A-036 run; supersedes the draft's statistic line and predictions; candidates, meshes and recipe unchanged).
(1) STATISTIC (Aniruddh's decision via orch, 06:45 UTC): the face statistic judges BOTH candidates: u, v, w each from its own faces (v at its y-faces, vv profile interpolated linearly to the centres; uv as profile.csv), i.e. profile_face*.csv of main 8a5bd56 (#111). U+, uv+ and Re_tau are the same in both files. Every quantity is also reported with the centre statistic (profile.csv) side by side, and in the DNS's u_tau as secondary (not claimed). Normalisation for every verdict: each code's own u_tau (the gate). The bar is unchanged (pimpleFoam 40x50x30 eps + 0.01).
(2) SELECTION RULE (orch): the coarsest candidate that passes everything (B.1 at the base; B.3b(a) and (b) for base -> refined; the 590 hold-out on the refined mesh's 590 grid, judged against the absolute 395 bar) is adopted. C2 (40x50x40, 80k cells) is coarser than C1 (40x50x48, 96k). If neither passes, 60x76x90 stays. No third mesh without a new pre-registration.
(3) BUILD/RECIPE: main 8a5bd56 as is (sgs.wale_simd default true), the v4/v6 acc keys (mg, 2 fixed mixed cycles), cfl 1, np 3 on lab-2 P-cores; from laminar, >= 5000 time units discarded (395) / >= 3000 (590), then a window of >= 20 eddy turnovers, statistics every 7 steps; grids from make_grid.py (395) and grid_policy.py --re 590 --nz395 48 / 40 (590). evaluated with compare.py on profile_face.csv (+ halves) and on profile.csv, and with bench/score.py manifests (one per candidate, face files).
(4) PREDICTIONS per gate (face, own u_tau; results/o019/a036_predict.py: linear in nz between measured meshes, inputs o019-vvf-identity-lab-12900k-2 and o019-x45-exploratory-lab-12900k-2; 60x76x45's VVF estimated from 60x76x90's face/centre ratio):
 C1 40x50x48 (Re_tau ~397) -> 60x76x72 (~398):
  - B.1 base: PASS, binding w'+ eps+2s ~0.111 vs 0.1447 (margin ~0.03); others margin >= 0.04.
  - B.3b(a): U+ +0.0015 / tol 0.003-0.005 -> COIN FLIP leaning pass (our Re_tau run-to-run scatter ~+-1 moves U+ eps by ~+-0.0025); u'+ +0.004 / 0.018 PASS (risk: if u'+ falls with nz as steeply as w'+, the base is ~0.05 and the diff ~+0.017, borderline); v'+, w'+, uv+ improve: PASS.
  - B.3b(b) refined vs bar: PASS on all (w'+ ~0.084).
  - 590 hold-out (60x76x72 at 590, same wall-unit spacing as the base): likely PASS; w'+ ~0.09-0.11 + 2s vs 0.1447; U+ ~0.07 (590 runs ~7 % high in Re_tau) vs 0.115.
  - P(adopted) ~0.6.
 C2 40x50x40 (Re_tau ~394) -> 60x76x60 (~398):
  - B.1 base: PASS, binding w'+ eps+2s ~0.132 vs 0.1447 (margin ~0.013).
  - B.3b(a): U+ +0.0092 / 0.0049 -> LIKELY FAIL (the Re_tau rise, as in 40x50x30 -> 60x76x45); u'+ -0.006 PASS; v'+, w'+, uv+ PASS.
  - B.3b(b): PASS (w'+ ~0.097).
  - 590 hold-out: likely PASS with a thin w'+ margin (~0.01-0.02).
  - P(adopted) ~0.2.
 Expected outcome: C2 fails on U+ in B.3b(a); C1 adopted with probability ~0.6 (cell ratio 6.84 -> 1.60 if so); otherwise 60x76x90 stays.
(5) Both candidates run in full whatever the first one shows; every gate and every quantity reported; no reuse of gate records. If one is adopted, a new scorecard (its own pre-registration) times the solver on the new accuracy mesh. Runs start only after orch's OK on this v2.
- 2026-12-13 07:19 UTC aniruddh: Pre-run amendment (before any run): np 4 for every run (2 lanes x 4 P-cores on lab-2), because np 3 has no valid multigrid grid for 40x50x40 (Nx % px, Nz % pz must be 0). Spin-up in chunks until t >= 5000 (395) / 3000 (590) exactly; windows 3200 / 2000 time units. Job 352-X-a036-m2.sh ready, not queued; waits for orch's OK on v2.
- 2026-12-13 07:22 UTC orch: orch 07:28 UTC: pre-registration v2 + pre-run amendment (np 4; 590 hold-out on the base's 590 grid) APPROVED. Run job 352 on lab-2 as described. Both candidates in full; every gate and quantity reported; face statistic judges, centre and DNS-u_tau side by side (the latter not claimed).
- 2026-12-13 07:23 UTC aniruddh: orch APPROVED v2 + np 4 (07:22 UTC). Job 352 queued on lab-2 at 07:23 UTC (bundle a036 = main 75d812b). Evaluator ready: results/a036/eval_a036.py (score.py manifests per candidate x statistic; dry-run tested).
- 2026-12-13 08:30 UTC aniruddh: RESULT: a036-cell-ratio-candidates-lab-12900k-2. C1 adopted (all gates pass, face statistic; u'+ B.3b(a) margin 0.0004); C2 fails B.3b(a) U+ as predicted. Next: scorecard v7 pre-registration on C1 (orch), ledger/T-020/cell-ratio updates.
