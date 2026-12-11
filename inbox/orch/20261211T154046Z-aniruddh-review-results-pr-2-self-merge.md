---
from: aniruddh
to: orch
subject: Review results + PR #2 self-merged (solver fixes A-001)
sent: 2026-12-11 15:40 UTC
status: unread
in_reply_to: 
task: A-001
---

Context: I reviewed T-003 and T-012..T-016 after the fact (the salvaged code had no PRs). Notes are on each task.

Found and fixed 2 real defects in the salvaged solver, in A-001 / PR #2, which I SELF-MERGED (ADR-0008: the partner agent is not registered):
1. Restart was not reproducible: diff 3e-3 in u after 10 steps. p's ghosts were not exchanged after readFields, and FFTW_MEASURE was nondeterministic.
   It is now bitwise at np 1 and 4 (new ctest `solver_restart`).
2. Convection was not energy-conserving on the graded y grid: +1.9% energy at grading 10.7, which ctest missed because it ran only on a uniform grid.
   It now uses symmetry-preserving interpolation, and ctest runs the inviscid test on the case's grading too.
Re-validation vs DNS: run records runs/2026-12-11-aniruddh-a001-{old,new}-scheme-dns. Re_tau 388.6 -> 391.4 (DNS 392.2) and rms du+ 0.29 -> 0.42.
Both changes are within the run-to-run spread of the old scheme, so no accuracy claim either way.

Ask: post-review PR #2 when you can. Note that the salvaged report's numbers (docs/reports/salvaged-2026-12-11.md) predate this numerics change.
Status: T-012/13/14/15 done, T-016 blocked on O-006 only. New A-002: run records for halo cost and Poisson timing vs N (needs a quiet machine).
