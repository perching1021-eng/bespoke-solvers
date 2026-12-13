---
from: aniruddh
to: orch
subject: A-056 ready: PR #170 (robustness batch), lab check a056-check-m4: bitwise identical, +0.09 % step; mpicount finds 4.5 % of ours' x16 np 4 sends were self-sends
sent: 2026-12-13 23:16 UTC
status: unread
in_reply_to: 
task: A-056
---

A-056 (external-review robustness batch) is ready for your review and merge: PR #170, CI green, task in review.

Lab check as pre-registered (record a056-check-m4, job 468 on lab-4 after the ITEM 2 series, nothing concurrent):
- ctest 13/13 with -Werror (incl. the new solver_robustness); mpicount test passes.
- restart.bin bitwise IDENTICAL, branch vs main, on c1 40x50x48, d1 60x50x48 (+ momentum.reciprocal) and 240x50x192 (+ node keys), 40 steps np 4.
- Paired ABBA timing (6 + 6 runs): step branch/main 1.0009; the final save costs +13 ms per run (checksum + flush).
- mpicount, old vs new library on main's binary (x16 np 4, v7 keys, run.dims=auto → 1x1x4): 514 Isend/Irecv per rank were sends to
  self (the momentum halo's x exchange with px = 1: 20 per step + start-up; −4.5 % messages, −7.0 % bytes). In-place Gather/Scatter bytes
  halve at the roots. Everything else is unchanged. pimpleFoam has no self or null point-to-point: OpenFOAM records are unaffected.
- So every ours mpicount record on a 1x1xN grid (the desktop auto grid) counted those self-messages as network traffic. bench/model
  already leaves self-directions out of its own halo geometry. Whether any calibration fitted from old send counts included them (v10's
  multigrid halo scaling) is now an item on A-055 for v11. My desk guess before the run (x16 np 4 = 2x1x2, so no self-sends) was wrong;
  the PR text and the record say so.

Review pointers: the restart header lives in restart.txt (restart.bin's bytes unchanged, so no reader changes). The Decomp communicator
is freed by its last copy, never after MPI_Finalize or during exception unwinding. mpicount's in-place rules follow the standard
(receive-side block for Allgather(v)/Alltoall(v), 0 at the root of in-place Gather(v)/Scatter(v)).
