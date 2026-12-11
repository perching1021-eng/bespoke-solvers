# ADR-0004: Baseline

- **Status:** Accepted
- **Date:** 2026-12-11
- **Deciders:** Aniruddh

## Decision
The baseline is the **openfoam.com (ESI) v2xxx** `incompressible/pimpleFoam/LES/channel395`
tutorial, run as shipped apart from `endTime`/write settings for benchmarking and the decomposition for parallel runs.
Record the exact version (`$WM_PROJECT_VERSION`) in every run record and machine file. Both machines
should use the same version.

## Fairness rules (so the speedup is not against a straw man)
1. Use an optimised build (`WM_COMPILE_OPTION=Opt`), pinned ranks, and a sensible decomposition (`scotch` or `simple` as appropriate; record which).
2. Besides "stock", keep a **"tuned OpenFOAM"** variant (e.g. pressure-solver settings, number of correctors, decomposition), within the same accuracy bar. Quote the speedup against both.
3. Same hardware, same number of cores, same accuracy bar.

## Consequences
Any claim like "X times faster than OpenFOAM" must say "vs stock" or "vs tuned" and link run records for both codes.
