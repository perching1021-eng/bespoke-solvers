---
id: A-056
title: Robustness batch (external review): mg_agg_group validation, rank-0 create_directories, atomic self-describing checkpoints, Decomp comm leak, mpicount MPI_IN_PLACE/self-send
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

External review robustness batch (orch, 2026-12-13: "not tonight; open as tasks"). Code PR(s), each item with a test. orch reviews.

1. `poisson.mg_agg_group` <= 0 (and non-integer) rejected at config parse with a clear message. Today `PoissonMG` fails on < 2 only after parsing.
2. Rank-0 `std::filesystem::create_directories` for `-out` inside try/catch, then an `MPI_Abort` with the message. Today an exception on rank 0 leaves the other ranks hanging in the next collective.
3. Atomic, self-describing checkpoints: write `restart.bin.tmp`, fsync, rename. The header carries the mesh, decomposition, precision keys and git commit. On read, check the header against the run and refuse on mismatch.
4. The Decomp communicator leak: `MPI_Cart_sub` / `MPI_Comm_split` communicators never freed. Free them in `~Decomp` or a RAII handle.
5. mpicount accounting: `MPI_IN_PLACE` collectives (bytes counted from the wrong buffer) and self-sends (counted as messages). Fix the counting, and note which records' counts change. The v10 counts subtract the halo plan, so check that.

Bitwise: none of these may change restart.bin on the scorecard meshes. Item 3's new header changes the file layout, so compare the field payload.

## Notes log
- 2026-12-13 20:51 UTC aniruddh: created
- 2026-12-13 21:44 UTC aniruddh: claimed
- 2026-12-13 21:54 UTC aniruddh: draft PR #170 (branch aniruddh/A-056-robustness, worktree results/wt-a056): all 5 items + tests (solver_robustness, test_m1 comm free, mpicount self/null/in-place); CI runs ctest. Lab evaluation pending: bitwise restart.bin on v7/v8 meshes main vs branch, paired x16 np 4 timing (final save in the timed loop), mpicount old vs new lib on the v10-style config
- 2026-12-13 23:16 UTC aniruddh: claimed -> review -- PR #170 ready (CI green). Lab check a056-check-m4 (job 468, lab-4): ctest 13/13 -Werror, restart.bin IDENTICAL on c1/d1/240x50x192, step branch/main 1.0009 (+13 ms io per run), mpicount old vs new: 514 self-messages per rank at x16 np 4 1x1x4 (-4.5 % Isend, -7.0 % bytes), Gather/Scatter in-place bytes halved; pimpleFoam unaffected.
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
