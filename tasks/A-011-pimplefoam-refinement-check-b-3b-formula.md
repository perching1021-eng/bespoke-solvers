---
id: A-011
title: pimpleFoam refinement check (B.3b formula) at 40x50x60 vs 60x76x90, plus stock 40x50x30 vs 60x76x45
status: done
owner: aniruddh
phase: 1f
module: cases/channel395/openfoam
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-13
---

## Goal
Aniruddh (2026-12-12, interactive): check whether pimpleFoam itself passes refinement gate B.3b at the mesh where ours fails it.
- Run pimpleFoam (stock numerics) on **40×50×60** and on the 1.5×-refined **60×76×90**, the same cell counts as ours' B.3b pair
  (`t017-z2-w24` vs `o009-ours-60x76x90-v1`). The wall-normal grading is OpenFOAM's own (simpleGrading 10.7028 per half).
- Apply B.3b's formula to OpenFOAM's pair: $\varepsilon_\text{ref} - \varepsilon_\text{base} \le k\sqrt{\sigma_\text{ref}^2 + \sigma_\text{base}^2}$ per quantity.
- Also, cheaply: OpenFOAM's stock mesh 40×50×30 (`o007-of-consistent`) against 60×76×45, which answers the limitation in T-020 (B.3b
  applied to ours only).

## Method
`run_accuracy.sh` gains `MESH=NXxNYxNZ` (cells per box; NY even, split over the two graded halves). The stock turbulent initial field is
mapped onto the new mesh with `mapFields -consistent`. The protocol is otherwise that of `o007-of-consistent`: T_HALF 1500, the first
third discarded, two halves, `to_profile.py`, `compare.py --halves`.

**Δt policy:** constant Courant number, like ours' CFL policy in its B.3b pair. Δt = 0.2 × (40 / NX): 0.2 at NX 40, 0.1333 at NX 60.

## Result goes to
T-020 §4 (refinement consistency) and the limitation paragraph.

## Notes log
- 2026-12-12 12:30 UTC aniruddh: created
- 2026-12-12 12:30 UTC aniruddh: claimed
- 2026-12-12 12:37 UTC aniruddh: PR #50 (run_accuracy.sh MESH). Desktop jobs from a66d907: 150-P 60x76x90 (dt 0.125), 151-E 40x50x60 (dt 0.2) started 12:34Z; 152-E 60x76x45 after 151. Outputs results/a011/<tag>/ on the desktop (errors.json, courant.txt). ETA 151 ~13:45Z, 150 ~17:00Z.
- 2026-12-12 12:37 UTC aniruddh: DECISION: 152 (60x76x45) now waits for 150 (60x76x90) so 150 does not share memory bandwidth after 151 ends (60x76x90 ran at 0.56 s/step while sharing).
- 2026-12-12 12:45 UTC aniruddh: Aniruddh: after these results, propose the B.3b redefinition (keep only 'refined run passes the OF bar') to orch as a SPEC-CHANGE PR with A-011 as evidence.
- 2026-12-12 13:28 UTC aniruddh: Running (UTC): d1 150-P OF 60x76x90 pid 2329283 (0.227 tu/s, shares d1 with 151; ETA ~18:05Z) + 151-E OF 40x50x60 pid 2329331 (ETA ~13:55Z); lab-12900k-2 152-P OF 60x76x45 pid 378739 (ETA ~14:30Z); lab-12900k-3 duplicate OF 60x76x90 pid 441972 (alone on the machine, 0.39 tu/s early rate, ETA ~16:40Z). Outputs results/a011/a011-of-<mesh>/ on each machine. Queued after: d1 160-X ours 40x50x60 perf; m2/m4/m5 200-X T-008 + 210-X perf series (OF, ours 60x76x90, ours 40x50x60).
- 2026-12-12 13:36 UTC aniruddh: 13:35Z: duplicate OF 60x76x90 on lab-12900k-3 stopped (board sensor gigabyte_wmi temp5 107 C > our 105 C limit, still rising; pkg only 80 C). The A-011 60x76x90 result now comes from d1 (ETA ~18:05Z). Requeue a duplicate on another machine only if the B.3b verdict is marginal.
- 2026-12-12 13:57 UTC aniruddh: 13:56Z OF 40x50x60 done, record a011-of-40x50x60: eps U+ 0.016, urms 0.065, vrms 0.101, wrms 0.083, uv 0.032, Re_tau 377.7 (4.4 %), vs stock 40x50x30 0.105/0.179/0.186/0.135/0.072, 345.1 (12.6 %). Refining z 2x makes pimpleFoam far more accurate. Transient: forcing Re_tau 375 from the first 300-unit window on, averaging from 1500 (forcing_retau.txt). Courant mean 0.317, max 0.979.
- 2026-12-12 14:31 UTC aniruddh: 14:30Z OF 60x76x45 done (lab-12900k-2), record a011-of-60x76x45: eps U+ 0.046, urms 0.084, vrms 0.120, wrms 0.109, uv 0.038, Re_tau 364.1 (7.8 %). B.3b on OF's stock pair (40x50x30 -> 60x76x45): part (a) PASS on all (every quantity improves), part (b) PASS. Pending: 40x50x60 -> 60x76x90 (d1, ~18:05Z).
- 2026-12-12 14:40 UTC aniruddh: 14:45Z queued a duplicate OF 60x76x90 on lab-12900k-5 (150-P-...-m5; alone on the machine, ETA ~18:00Z) for run-to-run spread on the 40x50x60 -> 60x76x90 B.3b pair; d1's run stays the primary.
- 2026-12-12 14:46 UTC aniruddh: 14:46Z duplicate 60x76x90 on -5 killed (board 107 C); re-queued on lab-12900k-4 (cool board), ETA ~18:10Z.
- 2026-12-12 16:22 UTC aniruddh: 60x76x90 done on d1 (record a011-of-60x76x90): B.3b PASS (a)+(b) on 40x50x60 -> 60x76x90. Lab-4 duplicate pending (~18:10Z).
- 2026-12-12 17:56 UTC aniruddh: 18:00Z: lab-4 duplicate (np 8) bitwise identical to d1's run (profiles cmp-equal): deterministic, no spread. Spread run queued: lab-4 job 151-P, np 6 (decomposition 1x3x2), ETA ~22:00Z, record a011-of-60x76x90-np6.
- 2026-12-12 21:17 UTC aniruddh: 21:20Z np-6 spread run done (record a011-of-60x76x90-np6). B.3b 40x50x60 -> 60x76x90 still PASS (a)+(b) on all. Run-to-run spread vs np 8: |d|/sigma_comb 0.44-1.09, but U+ 2.10 (0.0142 vs 0.0177), above part (a)'s U+ tol 0.0030: halves-sigma underestimates the U+ spread, so (a) can flip on U+ by chaos alone. No B.3b draft PR (waiting for Aniruddh).
- 2026-12-13 04:38 UTC aniruddh: claimed -> review -- Decision A (Aniruddh via orch 04:09 UTC): keep the full B.3b; no B.3b PR. Measurements done and registered (a011-of-60x76x45, a011-of-40x50x60, a011-of-60x76x90, -np6); pimpleFoam passes (a)+(b) on both pairs (ledger §5). Ensemble-sigma re-test of both codes moves to the ensemble-sigma ADR task after the report. Nothing left on my side: please set done.
- 2026-12-13 04:44 UTC orch: review -> done -- closed by decision A (Aniruddh 2026-12-13): B.3b kept full; data registered; no B.3b PR
