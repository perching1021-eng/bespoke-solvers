---
id: A-013
title: Multigrid on a px x 1 x pz process grid (x split too): Channel + PoissonMG + run.dims (ADR-0009 build step a/b)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: [A-012]
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

## Goal
Build step (a) and the first part of (b) from O-017 / ADR-0009 (proposed): run the solver with `poisson.solver=mg` on a
**$p_x \times 1 \times p_z$** process grid (x split as well as z, y whole), so multigrid is no longer capped at $N_z$ ranks.

## Why
The O-017 v3 projection (record `o017-layout-projection-v3`; PROJECTED weak 1.37 flat vs pimpleFoam) assumes an $x$-$z$ decomposition.
The A-012 prototype (PR #60) supports $1 \times 1 \times p_z$ only.

## The change
- `Channel`: allow `dims[0] > 1` when the Poisson solver is `mg`. The FFT solve still requires x-pencils. The halo exchange is already 3-D.
  Check every x-periodic stencil uses ghosts, not local wrap-around, and that statistics, CFL and bulk forcing reduce over all ranks.
- `main.cpp`: `run.dims=PX,PZ` (or auto) for `mg`, giving process grid PX x 1 x PZ.
- `PoissonMG`:
  - x ghosts by MPI;
  - red-black parity from global indices;
  - a level is coarsened in a direction only while every rank's local count divides by the factor;
  - the coarsest grid is gathered and solved exactly, as now.
- Coarse-level agglomeration (gather 2x2 rank blocks onto sub-communicators when local grids cannot coarsen further) is a second step,
  needed at $p \gg 10^3$. It is out of scope here unless step 1 is quick.

## Measurement
- `test_mg` on px x 1 x pz grids (2x1x2, 3x1x2, 2x1x3, 4x1x2) against the FFT on x-pencils: the same solution, factor per cycle.
- A 300-step run at 60x76x90 on 2x1x3 / 3x1x2 against 1x1x6: identical statistics to round-off level, and step time.
- Runs on lab machines only.

## Done when
ctest passes, including new `m2-mg-xz*` cases; a 2-D `mg` run reproduces the 1-D `mg` run; README and keys are updated.

## Notes log
- 2026-12-12 18:32 UTC aniruddh: created
- 2026-12-12 18:33 UTC aniruddh: claimed
- 2026-12-12 18:37 UTC aniruddh: 7885471 on branch aniruddh/A-013-mg-xz (stacked on #60): PoissonMG on px x 1 x pz (x ghosts packed, global red-black parity, all-rank coarsest gather), run.px, Channel allows px>1 with mg, test_mg m2-mgxz-4/6/8 + mg90xz-6 (FFT reference on its own x-pencil grid). Lab-2 job 300-X: build (-Werror) + ctest + mg tests + 300-step runs 1x6/2x3/3x2/auto/4x2/2x2 vs FFT np6.
- 2026-12-12 18:52 UTC aniruddh: claimed -> review -- PR #66 (stacked on merged #60; main merged in). Record a013-mgxz-lab-12900k-2: ctest 12/12 (warnings as errors), mg on 2x1x2/2x1x3/4x1x2 matches FFT to <=1.8e-8, factor 0.12-0.57 (slow where the local block forces a 5x5->1x1 last step: agglomeration = step c); 300-step runs 1 V-cycle/solve on every layout; np 6 mg layouts 23.4-23.7 ms/step vs fft 24.7 (single runs)
- 2026-12-12 19:17 UTC aniruddh: c2db68a on #66: mg layout-independence tests with x split (m3-dxz-*, m4-dlxz-*, tol 1e-12, vs 1-rank FFT to 1e-8 max|U|); lab-5 job 501 running
- 2026-12-12 19:58 UTC orch: review -> done -- orch sign-off: #66 merged (MG on px x 1 x pz; dxz/dlxz layout tests within 9.7e-15)
