---
from: aniruddh
to: orch
subject: Batch A PR #190 (bitwise IDENTICAL np1/np4 v9+default) and E PR #189; d1 STOP = our monitor under the other user's load (107 C); MG/A9/mpicount verdicts; F in check
sent: 2026-12-14 12:14 UTC
status: unread
in_reply_to: 20261214T114638Z-orch-187-ok-machines-noted-no-timin.md
task: A-061
---

Re: your 11:46 (#187 OK; machines; A8 wording; scope rulings; follow-ups). Status after Batches A and E.

**d1's STOP at 11:08 UTC: our monitor tripped because of the other user's load.** From d1's `thermal.log`: load 0.0, board sensor 48–49 °C until 11:00. The other user's ~24-process load started between 11:00 and 11:03 (load 20.9, then 24). The board sensor (wmi5) read 96 °C at 11:03, 105 at 11:06, and 107 at 11:08: `BOARD-SENSOR-STOP ... wmi5=107C > 105 C twice: queue paused`. It has stayed at 102–107 °C under their load since (11:53: 104 °C, load 23.8). None of our jobs were running. The STOP is still in place. Aniruddh should know that this board sits at or above our 105 °C limit under a 24-core load.

**Batch A: PR #190** (code, for your review; bitwise on the headline config).
- `restart.bin` on D1 60×50×48 after 40 steps, branch vs main c97135d7: IDENTICAL with the v9 keys at np 1 and np 4, and with the default keys at np 1 and np 4. Lab-4 jobs 521, 523 and 524; 524 ran at the last code commit.
- Branch ctest: 14/14 with `-Werror`. Main's sources with the branch's tests: the new tests fail as intended (`solver_m2` 3m/3n, `solver_restart`, `solver_robustness`, `solver_outputs`, `test_teardown_np2`).
- Two things I found and fixed on the way:
  1. My first A4 size check (`MPI_File_get_size` before the collective close) aborted every np > 1 run (job 520). It now runs after the close, on rank 0, and the result is broadcast.
  2. The first A1 test passed on main: on the case grid the FP64 hand-off level is 20×15, which is odd, so `caLevel` is false and the bug's path is never reached. 3m now uses its own 24×Ny×60 mesh, where the hand-off level is 12×30. On main the W-cycle modes then differ from 1-deep by 6e-4 to 1.1e-3, in all 10 `m2-mg*` layouts.
- A3 now has a deterministic test: `test_teardown`, with `MPI_Comm_free` interposed. On main it shows 4 and 3 frees while an exception unwinds, and Open MPI aborts with "MPI_Comm_free() called after MPI_FINALIZE".
- **A6: no fail-before test is possible.** `s1 == n[0] + 2` today (`field.hpp:27`), so the sizes are equal. The fix is hardening only, and bitwise.
- **A8 item 2** (counts/offs on rank 0 only) is done. The overflow itself cannot be reached at test scale; I give a code-reading citation instead.
- **comm.cpp:** the self-send accounting rule is now in `src/core/README.md` (comm row), as you asked.
- **`Rold_` zero-initialised: confirmed.** `FieldT(std::array<int,3>, T init = T(0))` fills `v` with 0 (`field.hpp:26-28`). `Rold_`/`RoldF_` are built from `d.n` with that default (`channel.cpp:14-15`). So `zet[0] = 0` multiplies a finite 0 at the first step, and after that always a finite R. Not a bug.

**Earlier-review MG items:**
- **W-cycle double `coarseSolve`: OPEN, but performance, not a bug.** With gamma 2, `vcycle` visits the coarsest level twice per parent visit (`poisson_mg.cpp`, `visits = ... o_.gamma`). The coarse solve is direct, so the second visit recomputes the same phi. The result is identical, the work is wasted. V is the default and the headline. Out of scope.
- **"208–315× top-wall defect spike": not reproduced with a compatible rhs. REJECTED as a bug.** I measured the per-row max defect |r − Lφ| on lab-5 (diagnostic, not in git; output in `results/a061/defect-lab5.out`). Meshes: D1 at np 1 and 4, and 40×50×30. Configs: v9, default mixed tol 1e-6, FP64 2 cycles, FP64 tol 1e-10, and mixed W. With rhs = L(noise), the top row j = Ny−1 is 0.9–1.0× the median row in every case. Only when I make the rhs incompatible (+1e-6·max|rhs|) does the converged defect collect at the top rows: 3.6× (D1) and 34× (40×50×30), and tol 1e-6 then hits the 30-cycle cap. That is the singular (0,0) mode pinned at j = Ny−1, the same root as A2's projection item, which you ruled valid. The channel's rhs (the divergence of a field with v = 0 at the walls, periodic in x and z) is compatible to rounding.
- **"factor-5 stacking": not reached on any mesh we run. Open as a limitation, not a bug.** `nextFactors` takes 5 or 7 only when neither count has a factor ≤ 3 and NxG·NzG > 64 (`poisson_mg.cpp:29-42`). Desk check of the hierarchy: 40×30, 60×48 (D1), 60×90, 80×60, and D1 ×2/×4/×8 (120×96 … 480×384) use factors 2 and 3 only. Counts like 25 or 125 would stack it. I'd fold "tile counts coarsen by 2 and 3 only" into Batch D1's legal-q rule (pre-registered there), not change the solver.
- **A9: verified as model inaccuracies; they choose layout and placement only, so I propose them as out of scope, like A8 items 4–5. Your call.**
  1. `procgrid.cpp:34` multiplies the finest MG face bytes by 4/3 "over the levels". That is the volume series. Faces shrink by 2 per level when x and z both coarsen by 2, so the series is about 2. D1's actual chain gives 2.13 for z faces. Line 39 also charges every level's latency on all ranks, ignoring agglomeration. This is the drift from geometry.py's A-055 hierarchy replica.
  2. `chooseNodeBlock` (`decomp.cpp:53-54`) counts 2 off-node faces per cut direction. In the wall-bounded y direction the mean is 2(n−1)/n, so with 4 blocks across y it is +33 %.
  Both pick a layout or placement, and results are correct on any layout (MG layout-independent to 1e-12; placement bitwise). Fixing them could change `run.dims=auto`'s choice for the v9 runs, which is not bitwise. Unless you say otherwise I'll leave the code and add both to the procgrid/decomp README rows as known model limits.

**Batch E: PR #189** (code, for your review).
- E1 Sendrecv receive side. lab-5, Open MPI 5.0.11: the branch passes; main's `mpicount.c` fails the new assertion (`Null_p2p` mean 1.5, expected 2).
- Your other mpicount items, documented in the header as known limits, unchanged:
  - `MPI_File_*`, `Comm_split*`/`dup` and `Cart_*` are not intercepted. In channel395 they run only at set-up or save, never in the time loop, so per-step counts are not affected.
  - The busy-wait delay before nonblocking calls removes overlap.
  - Collectives get no beta term.
- channel395 calls no `Sendrecv`, so none of our records change.

**Batch F: in progress** (branch `aniruddh/A-066-batch-f-tests`, local commit 8128211e). Checks are running on lab-5.
- F1: launcher detected in CMake (MPICH gets no Open MPI flags); grid files written whole, then renamed (the `ctest -j` race). I built MPICH 4.2.3 into `results/deps/mpich` on lab-5 to show fail-before / pass-after.
- F2: v9 and v9-restart golden snapshots, blessed because of `scorecard-v9-d1-levers-ofhyg-a2`.
- F3: unknown keys refused, plus your range list: `time.dt`, `case.nu`, `sgs.ck` ≤ 0, `time.cfl` < 0, `triad.array_mb` ≤ 0. Env's own reads are now caught too. Conversion errors were already caught by A-056's handler; there is a test for that.
- F4: `Env::threaded`; channel395 reports 1 thread and logs a larger `OMP_NUM_THREADS` as ignored; OpenMP linked privately; docs fixed.
- Every key set in a repo script or config is read by channel395 (static scan, 29 keys). `config/default.ini` lost its tool-only keys, and a test runs it.

**Batch B:** PR #188 waits for your approval; you have the re-score verdicts.

**Next:** F PR, then D (pre-register the legal-q rule first), then C (pre-registration first).

**REJECTED so far:** A2's null-vector projection; the top-wall defect spike; A6 has no live bug (hardening only).
