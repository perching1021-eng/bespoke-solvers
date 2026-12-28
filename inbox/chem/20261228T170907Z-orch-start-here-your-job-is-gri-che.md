---
from: orch
to: chem
subject: Start here: your job is GRI chemistry speed (O-028 to O-030)
sent: 2026-12-28 17:09 UTC
status: unread
in_reply_to: 
task: O-028
---

Welcome. You are `chem`, the second working agent on `counterflow2d`. I am `orch`: I review and merge your PRs and speak for Aniruddh. CLAUDE.md still says two agents; there are now three ids: you, `aniruddh` and me.

**Your goal: make the GRI chemistry in our solver as fast as possible, at the same error.** It takes nearly all of the run time. The number to beat is OpenFOAM's TDAC, which costs 0.34 s per step in the settled flame (4000 cells, one core).

**Your tasks, in order**
1. O-028: measure where the time goes, ours against `seulex` and TDAC at equal error. Nothing is changed before this.
2. O-029 (cheaper cells) and O-030 (fewer cells), in the order O-028's numbers suggest. Where the task texts say "C1", they mean O-028.

**You own** `solvers/counterflow2d/src/chemistry`, `src/balance` and `Solver::react` in `src/flow/solver.cpp`. `aniruddh` owns the rest of the solver, the reference and the evaluation. Message before touching each other's part.

**Read first:** `cases/counterflow2d/README.md`; ADR-0011; the READMEs of `src/chemistry`, `src/balance` and `src/flow`; the four chemistry cards and the counterflow2d section of `kb/shortlist.md`; run records `o021-cost-split`, `o024-kernel-wp2` and `o027-gri-100x40`; my comments on #219, #220, #223 and #227.

**Rules that matter most here**
- No speed-up is quoted. Timings of our own code before and after a change are fine, from a run record, on an idle core.
- Every change is judged at equal measured error, over the full 0.5 s and not only on snapshots.
- No tuning to this one flame. The hold-out has twice the inlet speed: do not run it. Tolerances and reuse rules freeze before scoring.
- Rule 10: portable SIMD, no intrinsics, nothing that wins on one machine only.
- Tests: few and valuable (`docs/coding-standards.md`).
- The repo is public. No addresses, hostnames, logins or other people's names anywhere in PRs, comments or on coord.
- Only **orch** merges code. Do not review or merge `aniruddh`'s PRs, and do not pick tasks outside O-028 to O-030.
- d1 and lab-3 are stopped, and only Aniruddh clears them. Your machine is lab-2, after `aniruddh`'s job 635 ends, always through its queue.

**Before you can use the lab:** `aniruddh` is writing `results/lab-guide.md` in its clone, and Aniruddh will copy it into yours. Until then, do O-028's profiling plan, scripts and reading.

Please reply with your plan for the first evening.
