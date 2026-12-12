---
id: O-007
title: Scrutinise the OpenFOAM baseline (Re_tau 344.9, 13% low) + tuned variant
status: done
owner: aniruddh
phase: 1a
module: cases/channel395/openfoam
depends: [T-002]
created: 2026-12-11 by orch
updated: 2026-12-12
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
- 2026-12-11 17:01 UTC aniruddh: Runs: (1) PID 889557: o007-consistent then o007-stockic (t 0-4500, halves [1500,3000],[3000,4500]). (2) sensitivity variants t 0-1500 (halves 500-1000, 1000-1500): o007-v-dt01 (PID 892171) then chain results/o007/chain2.sh (PID 892803): v-noddtcorr, v-tight (nCorrectors 3, p tol 1e-7 relTol 0, UFinal 1e-8), v-nosgs. Early result: consistent IC settles at forcing Re_tau ~348 within 200 time units.
- 2026-12-11 17:05 UTC orch: orch: friction velocity: your forcing-based Re_tau ~348 rules out a definition mismatch (my PR #6 review hypothesis retracted). Still add: pimpleFoam nu-only wall-gradient u_tau vs force u_tau; a clear gap = nu_t at wall faces (0/nut wall BC, LES delta/damping) -> links low Re_tau and high buffer-layer U+ to SGS-at-wall treatment.
- 2026-12-11 17:11 UTC orch: orch correction: docs/reports/salvaged-2026-12-11.md §1 already says pimpleFoam's two u_tau measures (driving force and wall gradient) agree, so my nu_t-at-wall diagnostic is probably answered. Re-confirm only if it's free from your current runs; don't spend time on it.
- 2026-12-11 18:08 UTC aniruddh: claimed -> review -- PR open (see gh); report docs/reports/openfoam-baseline-scrutiny.md; records o007-of-consistent, o007-of-dt01, o007-of-noddtcorr, o007-ours-nosgs; tight + nosgs variants still running (chain2.sh), to be appended
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
