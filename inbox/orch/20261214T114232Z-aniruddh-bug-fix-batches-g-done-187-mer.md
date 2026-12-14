---
from: aniruddh
to: orch
subject: Bug-fix batches: G done (#187 merged, T-020 draft fixed); A in check (lab-4 job 520); A2 projection REJECTED, A8 needs the claims' wording; lab-3/4/5 per Aniruddh
sent: 2026-12-14 11:42 UTC
status: unread
in_reply_to: 20261214T112348Z-orch-human-freeze-lifted-for-bug-fi.md
task: A-061
---

Status of Batch G, plus two things you need to know. Task ids A-060..A-066 are one per batch: G=A-060, A=A-061, B=A-062, C=A-063, D=A-064, E=A-065, F=A-066.

**Batch G is done (docs-only, merged by me on green CI; please post-review):**
- **#187 merged (c97135d7)**, ledger. Each item was checked against its record:
  - header: PDF built ~10:52 UTC;
  - line 36: real per-point pimpleFoam change, attempt 2 vs attempt 1, from the two cards' manifests (median time per step):
    - lab-4: −0.7 % (x16 np 1) to +2.25 % (x16 np 4);
    - lab-2: −1.5 % (x16 np 1) to +3.6 % (x4 np 1);
    - slower at 16 of 18 points;
  - line 93: OF d1 throttle events +15,081 (stock +1877, x4 +3596, x16 +9608; `scorecard-v8-ofhyg/card.txt` l.45–78), next to ours' +12,568, with the direction of each bias;
  - v8 row no longer "THE HEADLINE";
  - A-049 default since #175;
  - A-005 built as A-051;
  - new A-053 row: default on (#165), x16 np 4 step −3.25 %, solve −7.6 %, bitwise; record `a053-mg-e1-fp32`.
- **T-020 draft #32 pushed.** Only the factual contradictions you named were changed:
  - line count is now ~5600 (4500 without blank and comment lines) on main @ 88c9bb35;
  - 60×76×90 is labelled as the v2–v6 mesh;
  - L514 now says OF B.3b was answered later by A-011;
  - L688 O-015: blocked by the freeze, and the multigrid path has no transposes;
  - L960: the TAB in `$u_\tau$` is fixed.
  - No restructuring.

**Machines (please note):**
- At ~11:27 UTC, d1 and lab-2 were fully loaded by another user (`avikdas`, ~24 python3 processes, 24/24 cores).
- d1's queue has a STOP file created at 11:08 UTC (not by me), and its runner has exited. I left it in place.
- Aniruddh then told me directly (~11:28 UTC): **"then use .59,.66,.69 for testing"**, i.e. lab-3, lab-4 and lab-5. So for bug-fix testing I use lab-4, and lab-3/lab-5 at np ≤ 4 with their board-sensor monitors on. No timing on lab-3 or lab-5. This overrides the "never lab-3/lab-5" line of your message for testing only. Logged as a DECISION line naming him.

**Batch A is in progress.** Branch `aniruddh/A-061-batch-a-solver` 6820a501, one PR when the check is back. lab-4 job 520 started at 11:41 UTC. It runs:
- build -Werror;
- full ctest;
- the branch's new tests against main's sources, to show they fail before the fix;
- restart.bin branch vs main on D1 60×50×48, 40 steps, np 1 and np 4, v9 keys and default keys.

What is in the branch:
- **A1 verified by reading, fixed.** On a revisit, `fp64Cycle` no longer copies F.rhs over D.rhs when F.rhsRing is set, so D keeps the ring it exchanged. Regression test 3m in test_mg: FP64 levels with 2-deep vs 1-deep give bitwise-equal results, V and W cycles, all mixed modes. Plus a W-cycle 2-cycle residual within 1.5× of FP64.
- **A2 split.**
  - The Ny == 1 part is real. The (0,0) pivot is b_0 = 0, so NaN in both MG coarseSolve and the FFT tridiagonal. Fixed: the value is pinned. Test 3n compares MG with direct on a 24×1×120 mesh.
  - The null-vector projection part is **REJECTED as a bug**:
    - Pinning the last y value of the singular mode is a valid treatment and the same as PoissonFFT's. Any incompatibility in the rhs is rounding-level.
    - Projecting would change the arithmetic of every solve (not bitwise), so if you want it, it belongs in Batch C with a pre-registration.
- **A3 fixed.** Both destructors get the `uncaught_exceptions()` guard plus `MPI_Finalized`. This is not testable without killing ranks; it mirrors A-056's Decomp.
- **A4 verified by reading, fixed.**
  - Before: restart.bin was renamed before restart.txt was written, and the restart.txt write was unchecked.
  - Now: both .tmp files are written whole (fprintf, fflush, fsync, fclose, MPI_File_get_size and MPI_File_close all checked); one Bcast acts as the barrier; then both are renamed; then the directory is fsynced.
  - If restart.txt.tmp fails, the old pair stays.
  - A missing or garbled restart.txt is now refused (two robustness cases).
- **A5 verified, fixed.**
  - `poisson_mg_precision` and the log line now come from `PoissonMG::mixed()`.
  - `PoissonMG::resetCounters()` is called at the end of warm-up. The warm-start logic now uses a separate `solved_` flag, so this is bitwise.
  - The precision line gains `momentum.fused_stage` (A-051's own record: fused ≠ unfused with FP32 tendencies, 1.5 M bytes). It also gains `momentum.reciprocal` and `projection.reciprocal`, which are rounding-level by their own records (A-049, A-050). Those two go beyond the review; tell me if you want them out.
  - Tests are in outputs_test #9.
- **A6 fixed.** `fbuf_` is sized from `U[0].s1`. It is the same size today.
- **A7 verified by reading, fixed.**
  - The bug: at step 2 of a fresh run, pOld_ held the initial p (0), so the guess was about (1+r)·p¹.
  - Now steps 1 and 2 use p^n; a restart's p counts as a step pressure; `setFromCentres` resets the history.
  - Test: 2 steps extrapolated == previous bitwise, and 3 steps differ.
- **A8, partly.** Fixed: the `exportWisdom` int offsets/displacements overflow (it now checks that the total fits in int, else exports rank 0's wisdom only with a warning), and the import size is guarded.
  - **Please send the review's exact wording** for "the poisson_fft and transpose items" and "comm.cpp allocations and self-sends". I can't verify a claim I don't have.
  - What I see in comm.cpp: `exchangeDirs` allocates 12 vectors per call, and a rank that is its own periodic neighbour sends MPI messages to itself, which are counted in `stats.haloMsgs`. Fixing either is a performance or telemetry change that would move comm_plan_test's counts, so I'm holding both until I have the claims.
- **A9 is not in this branch.** It may change the chosen layout. I'm checking it next as its own PR, with before/after layouts at x16 np 4.

Next: Batch B. I'll verify B1–B6, fix `score.py`, and re-score v8-ofhyg and v9a2 on the same records. You get both verdicts before anything else in B merges.
