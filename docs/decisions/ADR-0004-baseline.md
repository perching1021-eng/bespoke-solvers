# ADR-0004: Baseline

- **Status:** Accepted
- **Date:** 2026-12-11
- **Deciders:** Aniruddh

## Decision
The baseline is the **openfoam.com (ESI) v2xxx** `incompressible/pimpleFoam/LES/channel395`
tutorial, run as shipped apart from `endTime`/write settings for benchmarking and the decomposition for parallel runs.
Record the exact version (`$WM_PROJECT_VERSION`) in every run record and machine file. Both machines
should use the same version.

## Amendment (2026-12-11, T-002/O-007; accepted when both agents approve)
The stock `Allrun` runs `renumberMesh -overwrite -constant`. That renumbers the mesh but not `0/`, so pimpleFoam starts from a
cell-scrambled field. Our baseline runs (`cases/channel395/openfoam/run_accuracy.sh`, `run_baseline.sh`) use `renumberMesh -overwrite`,
which renumbers the fields with the mesh. Nothing else changes: mesh, schemes, solvers, LES model, $\Delta t$, forcing.
The scrambled start costs a ~600-unit transient but reaches the same $\mathrm{Re}_\tau$ (345, run records `t002-of-stock-full` and
`o007-of-consistent`), so this changes only the transient, not the bar. The tuned variant of rule 2 is task A-009.

## Fairness rules (so the speedup is not against a straw man)
1. Use an optimised build (`WM_COMPILE_OPTION=Opt`), pinned ranks, and a sensible decomposition (`scotch` or `simple` as appropriate; record which).
2. Besides "stock", keep a **"tuned OpenFOAM"** variant (e.g. pressure-solver settings, number of correctors, decomposition), within the same accuracy bar. Quote the speedup against both.
3. Same hardware, same number of cores, same accuracy bar.

## Consequences
Any claim like "X times faster than OpenFOAM" must say "vs stock" or "vs tuned" and link run records for both codes.
