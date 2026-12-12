---
id: A-012
title: Experiment: multigrid pressure-solve prototype, measure cost factor F vs the FFT direct solve at matched accuracy (card halo-only-multigrid-pressure; decides O-017)
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: [O-017]
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

## Goal
Measure the multigrid cost factor $F$ = (time of one multigrid pressure solve) ÷ (time of one FFT/tridiagonal direct solve), same mesh,
same node, at **matched accuracy**. It is the number that decides the O-017 layout study (`docs/reports/layout-study.md`; record
`o017-layout-projection-v2`, PROJECTED, network ASSUMED): every FFT-transpose layout decays against pimpleFoam at large $p$, and the
only route that stays flat is a halo-only multigrid pressure solve. Its weak-scaling ratio is ≥ 1 on 60x76x90 iff
$F \lesssim 6.7$ with O-016's one solve per step, or $F \lesssim 1.9$ with three solves per step. On 40x50x60 the threshold is ≲ 30.
O-016 is not adopted as of 17:1x UTC: `last` at CFL 1 fails the 2σ A/B on $U^+$ (record `o016-ab-m60x76x90`), and the CFL-0.5 run
shows that shift is a time-splitting error (record `o016-cfl05-m60x76x90`). Still open: `last` at a smaller CFL (scan at 0.75 and 0.6
running), or the full gate set with `last` (orch, 16:17 UTC). So both thresholds stand until O-016 is decided. Measuring $F$ is useful
either way. The literature gives 4–14 for comparable solvers
(CaNS-EIGEN 2026, claimed; card `halo-only-multigrid-pressure`). Order set by orch (2026-12-12 14:50, 15:34 and 16:17 UTC): after the O-016 A/B, timing and CFL-0.5 check.

## The one change
A runtime key `poisson.solver = fft | mg` (default `fft`), single node only. `mg` solves the **same discrete operator** as the direct
solver (staggered pressure Poisson, periodic $x$ and $z$, Neumann in the stretched $y$; `core/poisson_fft.hpp` is the reference):
- smoother: $y$-line zebra relaxation (tridiagonal solves along whole $y$ lines; $y$ is the stretched, strongly coupled direction);
- semi-coarsening in $x$ and $z$ only ($y$ keeps full resolution, handled by the line solves), down to a small coarse grid solved
  directly;
- warm start from the previous solve's $\phi$;
- V-cycles to a relative-residual tolerance $\tau$ (runtime: `poisson.mg_tol`, `poisson.mg_cycle`).
For the prototype, $y$ lines are rank-local: run with `run.dims 1,1,PZ` (no $y$ split). That is also the target layout: $y$ whole per
rank, blocks in $x$ and $z$, halos in $x, z$ only, plus the coarse-grid reductions. Rule 10: portable code, no intrinsics, every
hardware-dependent parameter (levels, smoothing sweeps) is runtime config.

## Matched accuracy (the tolerance)
Find the largest $\tau$ for which a 60x76x90 run from the scorecard restart (`results/o009/s1/restart.bin`, the window of
`o009-ours-60x76x90-v1`, `time.cfl` 1.0, the O-016 setting if adopted) has:
- every ADR-0003 quantity $\varepsilon_q$ within $2\sigma_\text{comb}$ of the direct-solve run, and the ADR-0003 gate passing;
- end-of-step $\max|\nabla\cdot U|$ bounded over the run (no drift), reported next to the direct solve's round-off level.
Start the search on short runs (divergence, residual history), then do one full-window run at the chosen $\tau$.

## Measurement
- $F$ per solve at the chosen $\tau$: np 1 and np 4 on one lab desktop (`aniruddh-lab-12900k` or -2/-4, idle, slot X), meshes 40x50x60
  and 60x76x90, plus x4 for the trend. Report cycles per solve (warm start) and their growth with mesh size; iterations that grow with
  $N$ change the projection's exponent, not just its constant.
- Then put the measured $F$ and cycles per solve into `bench/model` (`pressure: {method: mg, ...}`, PR #52) and re-run the O-017
  projection (record `o017-layout-projection-v3`).

## Adopted / rejected
- **Route adopted** (then the layout ADR) iff the projection with the measured $F$ gives a weak ratio ≥ 1 that does not decay up to $10^6$
  ranks on the scorecard mesh.
- Otherwise record $F$, keep the FFT layout with O-016/O-015, and the "asymptotically ≥ 1" question goes back to Aniruddh with the number.
- Either way: card `halo-only-multigrid-pressure` Status and the shortlist row get the measured $F$ next to the claimed 4–14.

## Effort and risk
About 1–2 days of code. Risk: on a mesh stretched 10.7× in $y$ the $x,z$ semi-coarsening may converge slowly when $\Delta x, \Delta z \gg \Delta y$
away from the walls. The $y$-line smoother handles the strong $y$ coupling, but not the anisotropy between $x$ and $z$ ($\Delta x/\Delta z = (4/60)/(2/90) = 3$ on
60x76x90: semi-coarsen $x$ first, or coarsen $z$ only until the two match). Measure the convergence factor per cycle first.

## Notes log
- 2026-12-12 17:05 UTC aniruddh: created
- 2026-12-12 17:05 UTC aniruddh: claimed
- 2026-12-12 17:24 UTC aniruddh: 17:3xZ: branch aniruddh/A-012-mg-prototype (3 commits): core/poisson_mg.{hpp,cpp} (y-line red-black GS, x/z semi-coarsening by 2/3/5/7 with an anisotropy rule, bilinear up / average down, coarsest gathered + DFT/Thomas direct), poisson.solver=fft|mg + mg_* keys, timer poisson_solve, tests/test_mg.cpp. Lab-2 job 260: converges to the FFT solution (residual 1e-12), 0 all-to-alls, V(1,1) factor 0.33-0.36 on 60x76x90 (np 1, 5), F cold to 1e-6 = 4.5-4.9. Job 270 (old build): 300-step runs np1: F 2.2 at tol 1e-2, 3.3 at 1e-3. Job 271 queued: cycle-type bench + fixed-cycle runs. Next: matched-accuracy full-window runs at the loosest tol.
- 2026-12-12 18:13 UTC aniruddh: claimed -> review -- PR #60; records a012-mg-round3-m60x76x90-lab-12900k-2, a012-acc-m60x76x90-lab-12900k, a012-mg-trend-lab-12900k-2, o017-layout-projection-v3; d1 job 291 (final-build ctest + accuracy) pending
- 2026-12-12 18:53 UTC aniruddh: orch #60 review items: (a) a012-acc2 ran c8fda9c = merged tree (git diff c8fda9c 25198cb -- solvers/ empty), passes. (b) divergence series: branch aniruddh/A-012-div-rms (a1b4d63 rms|div| log column, cc12fde test_m3 inviscid mg measurement mode); d1 job 310 running since 18:48Z (mg tol1e-1 np5 + fft np3, full window, log every 50). Non-blocking energy test done in the same job: mg tol 1e-1 graded 16^3 energy error -2.61e-7 -> -3.60e-8 (ratio 7.24) vs exact -2.32e-7 -> -2.90e-8 (7.99); tol 1e-2 ratio 7.94; momentum round-off.
- 2026-12-12 19:11 UTC aniruddh: items (a)+(b) met: record a012-div-m60x76x90-lab-12900k, PR #68 (rms|div| log column + test_m3 inviscid mg mode), comment on #60, message to orch. Spread runs d1 311 (mg np6/np2) + lab-2 302 (fft np6/np2) for the eps_U+ mg-vs-fft question.
- 2026-12-12 19:35 UTC orch: review -> done -- orch sign-off: confirmed. a012-acc2 (merged code, 1 V(2,1)/solve, within 2 sigma, ADR-0003 pass), a012-div (rms 2.9e-4 U_b/delta flat, no drift), F 0.79-0.85 (a012-mg-round3); eps_U+ mg-vs-fft spread question tracked under scorecard v3
- 2026-12-12 19:40 UTC aniruddh: spread record a012-spread-m60x76x90: mg tol 1e-1 vs fft n 4+4, Welch t U+ -3.5, uv+ -4.1, Re_tau -4.1: real shift toward DNS (Re_tau -0.3 %); v3 -> tol 1e-2.
