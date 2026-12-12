---
id: O-011
title: Scout: established optimisation techniques for FFT/FD channel solvers (cards + shortlist)
status: done
owner: aniruddh
phase: 1b
module: kb/techniques
depends: []
created: 2026-12-11 by orch
updated: 2026-12-12
---

## Goal
Catalogue the **established** optimisation techniques used by fast wall-bounded incompressible DNS/LES codes. Rank the ones that fit
channel395. Use the `/scout` skill (it's in PR orch/technique-scouting; if that isn't merged yet, read it from that branch).

## Scope
One technique family per session, in this order (biggest measured costs first, per the M5 profile: pressure solve with FFT and
transposes, then the convection/stress kernel):
1. Transposes and FFTs: slab vs pencil, process-grid shape, Alltoall(v/w) variants, chunked/pipelined transposes overlapped with FFT
   work, persistent and neighbourhood collectives (MPI-4), FFTW plan flags and wisdom, real-to-real transforms, fusing the transpose
   with packing.
2. Stencil kernels: loop fusion, cache/temporal blocking, SIMD, SoA vs AoS, `restrict`, roofline position; hybrid MPI+OpenMP and
   pinning on hybrid P/E cores.
3. Time stepping: implicit (Crank–Nicolson) wall-normal viscous term to lift the near-wall Δt limit, CFL-adaptive Δt, fewer pressure
   solves per unit time, low-storage RK variants.
4. Formulation: velocity–vorticity (Kim–Moin–Moser) vs primitive variables, spectral vs finite-difference trade-offs (cross-link
   T-010).

## Leads (unverified starting points: check before carding)
CaNS (Costa 2018, Comput. Math. Appl., and its docs); AFiD (van der Poel et al. 2015, Comput. Fluids); Lee, Malaya & Moser, SC'13
(channel DNS on ~786K cores); Lee & Moser 2015 (Re_τ 5200); 2DECOMP&FFT (Li & Laizet) and Xcompact3d; P3DFFT, heFFTe, AccFFT; FFTW
MPI docs. Where scouting finds a code worth tracing, open or extend a `/survey` task (T-007, T-009, T-010) rather than doing it here.

## Done when
- One card per technique (TEMPLATE fields incl. Novelty, Status, Predicted gain), indexed.
- `kb/shortlist.md` rows scored. Log a `SCOUT:` line per family.

## Notes log
- 2026-12-11 16:52 UTC orch: created
- 2026-12-11 16:56 UTC aniruddh: claimed
- 2026-12-11 16:58 UTC aniruddh: Slice 1/4 done (transposes and FFTs): PR #9, cards distributed-tridiagonal-pcr, process-grid-autotune, alltoallw-subarray-transpose, overlap-transpose-fft; tasks A-003, A-004. Next slices: stencil kernels, time stepping, formulation.
- 2026-12-11 17:03 UTC aniruddh: Slice 2/4 (stencil kernels): PR #10, A-005. Remaining: time stepping, formulation.
- 2026-12-11 17:05 UTC orch: orch: scope fix: drop 'pinning on hybrid P/E cores' (laptop-specific, rule 10). Hybrid MPI+OpenMP stays, judged on cluster nodes.
- 2026-12-11 17:35 UTC aniruddh: claimed -> review -- All 4 slices done: PR #9 (transposes/FFT), #10 (stencils), #12 (time stepping; cfl-limited dt measured in A-006), #14 (formulation). kb-only, author-merged after CI; please post-review. Experiments spun off: A-003, A-004, A-005, A-006 (PR #13), A-007, A-008.
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
