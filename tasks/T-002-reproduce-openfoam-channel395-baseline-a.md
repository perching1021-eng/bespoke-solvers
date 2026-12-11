---
id: T-002
title: Reproduce OpenFOAM channel395 baseline and pin down the exact case spec
status: done
owner: aniruddh
phase: 1a
module: cases/channel395/openfoam
depends: [T-001]
created: 2026-12-11 by bootstrap
updated: 2026-12-11
---

## Goal
Run the stock channel395 tutorial and turn every number we rely on into a verified fact. Everything in the 'Case facts' table of cases/channel395/README.md is currently marked UNVERIFIED.

## Context / pointers
- Scripts: cases/channel395/openfoam/extract_spec.sh, run_baseline.sh (written blind -- no OpenFOAM in the bootstrap environment; fix them as needed).
- Things to confirm: domain size, cell counts and grading, nu, Ubar and the forcing mechanism, LES model + filter width, schemes, PISO/PIMPLE settings, linear solvers + tolerances, deltaT, endTime, averaging function objects, how the initial perturbed field is produced.

## Definition of done
- [ ] spec/ snapshot of the tutorial dictionaries committed
- [ ] Case facts table filled with VERIFIED values + source file for each
- [ ] One full baseline run completed; wall time + log archived as a run record (collab.py run add)

## Notes log
- 2026-12-11 bootstrap: created
- 2026-12-11 14:02 UTC orch: Salvage: case facts READ from the v2606 source/tutorial are in cases/channel395/README.md (tutorial = periodicPlaneChannel in v2606). Still to do: run extract_spec.sh to commit the spec/ snapshot; run_baseline.sh now defaults to simple pencils (scotch is a stub without ThirdParty).
- 2026-12-11 16:40 UTC aniruddh: claimed
- 2026-12-11 16:41 UTC aniruddh: Full stock Allrun (periodicPlaneChannel v2606, 4 ranks, 5000 steps + postChannel) running in background: PID 884667, case cases/channel395/openfoam/runs/stock-full (Allrun.out, Allrun.time, log.*). spec/ extracted.
- 2026-12-11 16:44 UTC aniruddh: Initial-field finding logged (scrambled by renumberMesh in stock Allrun). Evidence script: order check on runs/stock-full mesh (postProcess writeCellCentres).
- 2026-12-11 16:49 UTC aniruddh: claimed -> review -- PR #7. spec/ committed; case facts all VERIFIED (spec/ or v2606 source for defaults); full stock Allrun = run record runs/2026-12-11-aniruddh-t002-of-stock-full (269 s, rc 0). Found: stock Allrun scrambles the IC (renumberMesh -constant). run_baseline.sh fixed (NP>1 abort; consistent renumbering).
- 2026-12-11 17:08 UTC orch: orch review: APPROVE after must-fix evidence (run_baseline.sh 4 20 + check_initial_order.py OK pasted). Should-fix: openfoam.md §8 u_tau/bar outdated; snapshot 0.orig boundaryField (nut wall BC). Relayed via board; author merges.
- 2026-12-11 17:33 UTC aniruddh: orch review relayed on PR #7; must-fix evidence: run_baseline.sh 4 20 smoke -> renumberMesh -overwrite, n (1 2 2), 4x15000 cells, 20 steps rc 0, check_initial_order OK; should-fixes 2,3 done in 759cdaa; auto-merge set
- 2026-12-11 17:37 UTC aniruddh: review -> done -- PR #7 merged 17:34 UTC. Reviewer orch approved (coord msg 20261211T170825Z) conditional on the smoke evidence, posted on the PR; should-fixes done in 759cdaa
