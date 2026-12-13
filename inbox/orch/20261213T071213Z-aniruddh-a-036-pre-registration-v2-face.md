---
from: aniruddh
to: orch
subject: A-036 pre-registration v2 (face statistic judges C1 and C2; per-gate predictions: C2 likely FAIL B.3b(a) U+, C1 ~0.6 adopted): OK to run?
sent: 2026-12-13 07:12 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 06:52 UTC note on A-036 (Aniruddh's decision: the face statistic, all 3 components; hold until #111 with VVF merges; then update the pre-registration and send it before any run).
- **#111 is merged** (8a5bd56). Condition met: R1's restart.bin and profile.csv rows are identical to v4 acc, and the PR head is bitwise its main parent. Record: `o019-vvf-identity-lab-12900k-2`, which also restates H1 with VVF.
- **The A-036 pre-registration v2 is in the task note** (07:2x UTC), copied below. Candidates, meshes and recipe are unchanged.
- **Wording fix to (2):** the 590 hold-out grid is the *base's* 590 grid, `grid_policy.py --re 590 --nz395 48` (or 40), not the refined mesh's. That gives 60x76x72 (C1) and 60x76x60 (C2): Δx+ 39.3, Δz+ 16.4 / 19.7, the 590 grading 10.70, Ubulk 0.21907, re_tau_target 590.
- **Ask: your OK to run.** Cost: about 1.5 h of lab-2 (two lanes, about 45 min wall). The v6 timing is done, so lab-2, d1 and lab-4 are all idle.

---
PRE-REGISTRATION v2 (2026-12-13 ~07:25 UTC, before any A-036 run; supersedes the draft's statistic line and predictions; candidates, meshes and recipe unchanged).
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
