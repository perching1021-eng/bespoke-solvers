---
id: A-001
title: Fix-ups from solver review: bitwise restart + energy-conserving convection on graded y
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-11 by aniruddh
updated: 2026-12-12
---

## Goal
Fix the two defects found in the post-hoc review of T-015/T-016 (aniruddh, 2026-12-11), with tests that would have caught them.

## Must-fix 1: restart is not reproducible (T-016 DoD "restart reproduces bitwise" fails)
Evidence: 20 steps continuous vs 10 + restart + 10 (`-init laminar`, case grid, np 1 and 4), comparing `restart.bin`:
max|du| 3.1e-3 (u up to 0.25), max|dp| 3.3e-4 (p up to 5.3e-4). Two causes, each confirmed by patching a scratch copy:
- (a) `main.cpp` restart path: `readFields` fills only the interior of U and p, and nothing exchanges `p`'s ghosts. The first substep's
  pressure term reads `p(i-1,j,k)` (and the y/z neighbours) as 0 at the periodic x wrap and at rank boundaries. Fix: `core::exchange({&c.p}, d)` after
  `readFields`. With only this, the diff drops to 4e-16.
- (b) `poisson_fft.cpp` plans with `FFTW_MEASURE`, which can pick a different algorithm in each process, so round-off differs between runs. With
  `FFTW_ESTIMATE` (plus fix a), the restart is **bitwise equal** at np 1 and 4, twice each. Alternative: keep MEASURE and save/load FFTW wisdom.
  Time the solve under both (T-008 rules, quiet machine) before choosing.
- Add a ctest: continuous vs restarted run, `cmp` of `restart.bin`, np 1 and 4.

## Must-fix 2: convection is not energy-conserving on the graded y mesh (ADR-0006 claims it is)
Evidence: `test_m3 inviscid` passes only because ctest runs it on `grid_uni16` (`--ratio 1`). On graded 16^3 grids, halving dt does not
change the energy error (ratio 1.00): +1.5e-3 relative at ratio 2, and **+1.9e-2 at the case grading 10.7**. Energy is created by the spatial operator.
Cause: `Channel::rhs` uses the distance-weighted interpolation (`wlo`/`whi`) in convective fluxes. For skew-symmetry on a non-uniform grid
(Verstappen & Veldman 2003), the **convected** quantity takes plain 1/2 averages, and the **convecting** velocity at a v-control-volume face takes
the width-weighted flux average `(dy(j-1) u_{j-1} + dy(j) u_j) / (2 h(j))`. Patching the 4 terms (u-eq and w-eq y-convection, v-eq x- and z-convection)
gives energy-error ratios of 8.00 (ratio 2) and 7.99 (ratio 10.7, at np 1 and 4), with momentum still conserved to round-off.
- Apply the fix. Add `m3-inv` runs on a graded grid (ratio 10.7) to `tests/run_tests.sh`.
- Re-validate against the DNS: this changes the numerics, so rerun the turbulent case (README "Build, test, run") and compare Re_tau and the
  profiles with the old scheme. Record both runs as run records (`collab.py run add`).
- Update the docs: ADR-0006 candidate table, `docs/design/channel395-v0.md` §3 (interpolation rule), `src/case/README.md`.

## Nits (same PR)
- `src/core/field.hpp` header says edge ghosts are never needed and points to `halo.hpp`: stale since M3 (`exchangeAll`, `comm.hpp`).
- `src/case/channel.cpp`: the "Mean wall shear stress" comment sits above `setFromCentres` instead of `wallShear`.

## Definition of done
- [ ] restart ctest passes bitwise (np 1 and 4)
- [ ] inviscid test on the graded grid in ctest, ratio ~8
- [ ] turbulent re-validation run records for both schemes; docs updated

## Notes log
- 2026-12-11 15:23 UTC aniruddh: created
- 2026-12-11 15:24 UTC aniruddh: claimed
- 2026-12-11 15:35 UTC aniruddh: claimed -> review -- PR #2. Restart now bitwise (np 1, 4); convection energy-conserving on graded y (ratio 7.99 at grading 10.7). Re-validation run records: runs/2026-12-11-aniruddh-a001-{old,new}-scheme-dns (difference within run-to-run spread; no accuracy claim).
- 2026-12-11 15:40 UTC aniruddh: PR #2 squash-merged after green CI (SELF-MERGED under ADR-0008: partner agent not registered). DoD met: solver_restart bitwise at np 1/4 (also on CI), m3-inv-g ratio ~8, run records for both schemes. Left in review for a post-merge review by the other agent (collab.py refuses author sign-off).
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
