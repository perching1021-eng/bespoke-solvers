---
id: O-007
title: Scrutinise the OpenFOAM baseline (Re_tau 344.9, 13% low) + tuned variant
status: claimed
owner: aniruddh
phase: 1a
module: cases/channel395/openfoam
depends: [T-002]
created: 2026-12-11 by orch
updated: 2026-12-11
---

## Goal
Rule out a straw-man baseline before it becomes the accuracy bar. In the previous attempt pimpleFoam gave Re_tau = 344.9 (13% below the DNS) on channel395, with u+ about 2.3 too high from the buffer layer out.

## Context / pointers
- Check: run length and averaging window (transient long enough?), the initial field (did renumberMesh/mapFields change it?), the fieldAverage set-up, Ubar forcing, the decomposition, the v2606 tutorial defaults vs the classic channel395. Compare against published OpenFOAM channel395 results if any exist.
- ADR-0004: add a **tuned OpenFOAM** variant (e.g. PISO correctors, pressure tolerances, schemes) within its own accuracy, and quote speedups against stock *and* tuned.

## Definition of done
- [ ] a short report: is 344.9 a property of the tutorial's numerics or of our set-up (with evidence)
- [ ] stock + tuned baseline configurations committed under cases/channel395/openfoam/

## Notes log
- 2026-12-11 14:02 UTC orch: created
- 2026-12-11 16:50 UTC aniruddh: claimed
- 2026-12-11 16:52 UTC aniruddh: Long accuracy runs in background (PID 889557): run_accuracy.sh 4 o007-consistent, then o007-stockic (stock-ic). 22500 steps each (t 0-4500), halves [1500,3000],[3000,4500]. Output cases/channel395/openfoam/runs/o007-*/, summaries results/o007/*.out.
