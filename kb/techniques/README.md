# Technique catalogue

One card per technique or anti-pattern, written so it says **when** it applies, not just what it is.
Add new cards to the index below.

## Taxonomy
1. **Exploit problem structure.** Homogeneous or periodic directions (FFT, fast diagonalisation), structured grids (stencils, no indirection), constant coefficients (precomputation), symmetry.
2. **Linear solvers.** Direct structured solvers (FFT, Thomas, cyclic reduction, PCR), multigrid (geometric vs algebraic), Krylov variants (pipelined or communication-avoiding CG), preconditioning.
3. **Time integration.** Low-storage RK, IMEX splitting, projection vs PISO, adaptive $\Delta t$, fewer pressure solves per unit time.
4. **Memory and data layout.** SoA, alignment, padding, loop fusion, cache and temporal blocking, kernel fusion, precision.
5. **Parallel decomposition and communication.** Slab vs pencil, halo overlap, non-blocking or persistent MPI, neighbourhood collectives, transposes, hybrid MPI+OpenMP, topology-aware placement.
6. **Synchronisation.** Fewer global reductions, fused reductions, asynchronous or delay-tolerant schemes (cf. Prof. Konduri's 2014 paper on asynchronous finite-difference schemes, which he shared).
7. **I/O.** Parallel or asynchronous I/O, output frequency, in-situ statistics.
8. **Build and compiler.** Flags, vectorisation reports, LTO/PGO, `restrict`, fast-math caveats.

## Index
| Card | Category | Kind | Evidence |
|---|---|---|---|
| [fft-tridiagonal-poisson](fft-tridiagonal-poisson.md) | 1, 2 | technique | implemented + verified in `solvers/channel395` (`core/poisson_fft`); compare with CaNS/AFiD in T-007 |
| [global-reductions-per-step](global-reductions-per-step.md) | 6, 2 | anti-pattern | measured (pimpleFoam 394.5/step vs ours 3) |
| [distributed-tridiagonal-pcr](distributed-tridiagonal-pcr.md) | 2, 5 | technique | claimed (Diez Sanhueza, Peeters & Costa 2025) |
| [process-grid-autotune](process-grid-autotune.md) | 5 | technique | claimed (cuDecomp, 2DECOMP&FFT docs) |
| [alltoallw-subarray-transpose](alltoallw-subarray-transpose.md) | 4, 5 | technique | claimed (Dalcin et al. 2019) |
| [overlap-transpose-fft](overlap-transpose-fft.md) | 5, 6 | technique | claimed (FLUPS, CROFT) |
| [fused-rk-stage-kernel](fused-rk-stage-kernel.md) | 4 | technique | verified: adopted, default since 2026-12-16 (A-071; A-051, `momentum.fused_stage`: x16 np 4 step −9.0 % FP64 bitwise, −5.3 % on FP32 tendencies; predictions missed slow); A-005 had rejected it while compute-bound |
| [temporal-blocking-across-rk-stages](temporal-blocking-across-rk-stages.md) | 4 | anti-pattern | structural (global pressure solve per stage) |
| [cfl-limited-time-step](cfl-limited-time-step.md) | 3 | technique | verified (A-006: $\Delta t$ 0.3 at unchanged accuracy; CaNS `chkdt` read) |
| [pressure-once-per-rk-step](pressure-once-per-rk-step.md) | 3, 2 | technique | claimed (Le & Moin 1991; Sanderse & Koren 2012) |
| [rk-stability-per-stage](rk-stability-per-stage.md) | 3 | technique | claimed (stability theory) |
| [fourth-order-staggered-xz](fourth-order-staggered-xz.md) | 1, 3 | technique | claimed (Morinishi et al. 1998) |
| [multigrid-kernel-fusion](multigrid-kernel-fusion.md) | 4, 2 | technique | claimed (Williams et al. SC12); queued (A-030), smoother measured bandwidth-bound |
| [fourier-pseudospectral-xz](fourier-pseudospectral-xz.md) | 1, 3 | technique | claimed (KMM 1987; Lee & Moser 2015) |
| [node-aware-alltoall](node-aware-alltoall.md) | 5 | technique | claimed (Kinkead et al. 2025; TuNA 2024; collective benchmarks) |
| [reduced-precision-transpose](reduced-precision-transpose.md) | 5, 4 | technique | claimed (heFFTe mixed-precision FFTs; Karp et al. 2024, channel flow) |
| [fp32-state-fp64-accumulation](fp32-state-fp64-accumulation.md) | 4, 5 | technique | claimed (Karp et al. 2024–2025; Siklósi et al. 2025); FP32 RK tendencies verified in our code (A-046: x16 np 4 step −9.0 %, accuracy n = 3 survives) |
| [anisotropic-les-length-scale](anisotropic-les-length-scale.md) | 1, 3 | technique | claimed (Trias et al. 2017, 2025; channel $Re_\tau = 395$) |
| [mean-advection-shift](mean-advection-shift.md) | 3, 1 | technique | claimed (Bernardini et al. 2013; FARGO/PLUTO orbital advection) |
| [asynchrony-tolerant-halos](asynchrony-tolerant-halos.md) | 6, 5, 3 | technique | claimed (Donzis & Aditya 2014 onward; compressible codes only) |
| [gpu-resident-pencil-solver](gpu-resident-pencil-solver.md) | 5, 4 | technique | claimed (cuDecomp docs; PASC 2022) |
| [y-pencil-home-layout](y-pencil-home-layout.md) | 5, 1 | technique | claimed (standard 2D-pencil transposes; counts derived on paper for O-017) |
| [halo-only-multigrid-pressure](halo-only-multigrid-pressure.md) | 2, 5 | technique | claimed (CaNS-EIGEN 2026; Gholami et al. 2016; Ibeid et al. 2020) |
| [bisection-limited-alltoall](bisection-limited-alltoall.md) | 5 | anti-pattern (projection) | claimed (Ibeid et al. 2020 eq. 12; Gholami et al. 2016) |
| [communication-avoiding-mg-smoothing](communication-avoiding-mg-smoothing.md) | 5, 2 | technique | claimed (Williams et al. SC12; Singh 2012); counts derived (A-037); interpolation into ghosts is our idea |
| [warm-start-pressure-correction](warm-start-pressure-correction.md) | 2, 3 | technique | claimed (textbook initial guess); gated by ADR-0009 (one cold cycle shifts statistics) |
| [fewer-pressure-iterations](fewer-pressure-iterations.md) | 2 | technique | measured in counterflow2d: absolute stop saves more than half of the iterations, old solutions as a first guess rejected |
| [krylov-on-x-lines](krylov-on-x-lines.md) | 2, 5 | technique (counterflow2d) | counts derived on paper, times projected; not worth building now |
| [node-aware-halo-placement](node-aware-halo-placement.md) | 5 | technique | claimed (Gropp 2019; Niethammer & Rabenseifner 2018); counts derived (A-037) |
| [mg-agglomeration-schedule](mg-agglomeration-schedule.md) | 2, 5 | technique | claimed (Reisner, Olson & Moulton 2018; PETSc; HPGMG-FV) |
| [axis-concurrent-halo-exchange](axis-concurrent-halo-exchange.md) | 5 | technique | claimed (standard; Collom et al. 2025 persistent exchanges) |
| [reduced-precision-mg-halos](reduced-precision-mg-halos.md) | 5, 4 | technique | claimed (mixed-precision multigrid surveys) |
| [overlap-mg-halo-smoothing](overlap-mg-halo-smoothing.md) | 5, 6 | anti-pattern at $\ge 3\cdot10^5$ ranks | counts derived (A-037): removes no message or synchronisation |
| [hybrid-mpi-openmp](hybrid-mpi-openmp.md) | 5 | technique | claimed (mixed results in the literature); our kernels have no OpenMP |
| [skip-stage-projection](skip-stage-projection.md) | 3 | technique | derived (O-016's splitting error, scaled to one stage) |
| [division-free-stencils](division-free-stencils.md) | 4 | technique | verified: measured in our code (A-049 `momentum` −64.7 %, step −22.3 %; A-050 −4.4 % more; accuracy survives n = 3 each) |
| [coarse-les-sgs-models](coarse-les-sgs-models.md) | 1 | technique | claimed (Rozema et al. 2015 AMD; Vreman 2004; σ-model); AMD rejected as tested in our code (A-048: refined C2 diverges at CFL 1.0) |
| [wall-modelled-les](wall-modelled-les.md) | 1, 3 | technique | claimed (WMLES literature); a-priori gate-tolerance probe proposed |
| [sparse-w-method-chemistry](sparse-w-method-chemistry.md) | 3, 2 | technique (counterflow2d) | operation counts computed (`solvers/counterflow2d/tools/gri_sparsity.py`); speed-ups claimed |
| [simd-batched-chemistry](simd-batched-chemistry.md) | 4 | technique (counterflow2d) | claimed (Curtis et al. 2022; Stone & Niemeyer 2016) |
| [reduced-precision-chemistry-matrix](reduced-precision-chemistry-matrix.md) | 4, 2 | technique (counterflow2d) | accuracy measured in our code (record `o038-chemistry-32-bits`); times are laptop indications |
| [balanced-splitting](balanced-splitting.md) | 3 | technique (counterflow2d) | claimed (Wu, Ma & Ihme 2017) |
| [multirate-transport-stages](multirate-transport-stages.md) | 3 | technique (counterflow2d) | claimed (Abdulle & Rosilho de Souza 2022); not measured |
| [reuse-chemistry-between-steps](reuse-chemistry-between-steps.md) | 2 | technique (counterflow2d) | verified (record `speedups-timing`): cold cells 14.1 % less time, adopted; kept matrices 0.9 %, rejected |
| [group-similar-cells-chemistry](group-similar-cells-chemistry.md) | 2 | technique, rejected (counterflow2d) | verified as a count (record `o030-grouping`): 51 to 92 % of the integrations would stay |
| [chemistry-load-balancing](chemistry-load-balancing.md) | 5 | technique (counterflow2d) | claimed (DLBFoam 2021) |
