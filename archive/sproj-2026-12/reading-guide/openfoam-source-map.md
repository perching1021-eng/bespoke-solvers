---
tags: [reading-guide, source]
---
# OpenFOAM source map, in reading order

Paths are relative to `$WM_PROJECT_DIR` and follow the **ESI layout**. Foundation paths differ in places; use `find $WM_PROJECT_DIR/src -name '<file>'` if one is missing. Read **only what is listed**: the tree is huge, and opening it blindly wastes time and tokens.

## Stage 1: the solver loop (1–2 h)
1. `applications/solvers/incompressible/pimpleFoam/pimpleFoam.C`: the time loop. Foundation 11+: `applications/modules/incompressibleFluid/`.
2. `.../pimpleFoam/UEqn.H`: momentum assembly; `fvOptions(U)` is where `meanVelocityForce` enters.
3. `.../pimpleFoam/pEqn.H`: the pressure equation and flux correction (compare with [[01-channelfoam-overview]] step 3).
4. `src/fvOptions/sources/derived/meanVelocityForce/` (ESI) or `src/fvConstraints/meanVelocityForce/` (Foundation): the bulk-velocity forcing and its global volume averages.

*Look for:* every `gSum`, `gMax`, `gAverage`, `reduce(`. Each is a global reduction. Note them in [[journal]].

## Stage 2: the matrix and the solvers (half a day)
5. `src/OpenFOAM/matrices/lduMatrix/lduAddressing/`: the face-based addressing (`lowerAddr`, `upperAddr`).
6. `src/OpenFOAM/matrices/lduMatrix/lduMatrix/lduMatrixATmul.C`: **the SpMV (`Amul`)**, the kernel analysed in [[03-roofline]]. See how the interface (halo) update brackets it: `initMatrixInterfaces` and `updateMatrixInterfaces`.
7. `src/OpenFOAM/matrices/lduMatrix/solvers/PCG/PCG.C`: count the `gSumProd` / `gSumMag` calls per iteration. Those are the reductions.
8. `src/OpenFOAM/matrices/lduMatrix/preconditioners/DICPreconditioner/`: purely local, which is why iterations rise with ranks.
9. `src/OpenFOAM/matrices/lduMatrix/solvers/GAMG/`: agglomeration and the coarsest-level solve (another global coupling).

## Stage 3: the halo machinery (half a day)
10. `src/OpenFOAM/matrices/lduMatrix/lduAddressing/lduInterface/processorLduInterface*`: how coefficients cross processor boundaries.
11. `src/finiteVolume/fields/fvPatchFields/constraint/processor/processorFvPatchField.C`: halo update for fields (`initEvaluate` / `evaluate`).
12. `src/Pstream/mpi/` (`UPstream*.C`, `allReduce*`): where OpenFOAM's `reduce` turns into `MPI_Allreduce` and point-to-point calls. This is what `mpicount` intercepts.

## Stage 4: field algebra cost (optional)
13. `src/OpenFOAM/fields/Fields/Field/FieldFunctions*`, `tmp/`: why `a*b + c` allocates and streams temporaries.
