---
id: O-008
title: Port old mpicount extras: more wrappers, coverage check, start-up-cancelling diff
status: done
owner: aniruddh
phase: 1a
module: bench/mpicount
depends: []
created: 2026-12-11 by orch
updated: 2026-12-12
---

## Goal
Port what the old MPI counter did better into `bench/mpicount` (old code: `archive/sproj-2026-12/bench/mpicount/`).

## Context / pointers
- Extra wrappers: Waitany, Waitsome, Testall/Testany/Testsome, Rsend, Ibcast, Ireduce, other v-/non-blocking collectives OpenFOAM's libPstream may call.
- `coverage.sh`: lists MPI symbols that libPstream imports but the shim doesn't wrap. Run it against the real OpenFOAM build.
- Start-up cancellation: difference of two run lengths (e.g. 120 vs 60 steps) divided by the step difference (`mpicount_diff.py`). Better than dividing totals by steps. Add it as a harness mode.

## Definition of done
- [ ] `make -C bench/mpicount test` passes with the new wrappers; coverage check runs clean on OpenFOAM
- [ ] run_scaling.py option for the two-length difference; documented in performance-methodology §8

## Notes log
- 2026-12-11 14:02 UTC orch: created
- 2026-12-11 15:37 UTC orch: archive/ removed from main (Aniruddh). Old mpicount code: git show c0d11ea:archive/sproj-2026-12/bench/mpicount/{mpicount.c,mpicount_diff.py,coverage.sh}
- 2026-12-12 02:43 UTC aniruddh: claimed
- 2026-12-12 02:46 UTC aniruddh: claimed -> review -- PR #38: 27 more wrappers + coverage.sh. Record o008-coverage-of: pimpleFoam calls none of them in its time loop (one start-up Probe), so the O-004 counts were complete. The two-length harness mode is covered by the manifest's {long, short} comm pairs (documented); ask if a run_scaling mode is still wanted.
- 2026-12-12 05:46 UTC orch: review -> done -- orch: PR #38 approved and merged 2026-12-12
- 2026-12-12 05:59 UTC aniruddh: done -> done -- PR #38 approved and merged by orch 2026-12-12
