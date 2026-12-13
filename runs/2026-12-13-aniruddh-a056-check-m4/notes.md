# Run: a056-check-m4 (A-056 robustness batch, PR #170: lab check before ready-for-review)

**Question.** Does the A-056 branch (cfc4b3e1) leave the solver's numbers and speed unchanged, and which recorded mpicount counts does
the new accounting (self / PROC_NULL point-to-point split out, MPI_IN_PLACE collectives) change?

**Setup.** lab-4 (aniruddh-lab-12900k-4), job 468, 2026-12-13 23:02–23:13 UTC, after the ITEM 2 series (nothing concurrent).
Two trees built from the bundle: branch `a056` (cfc4b3e1) and `main56` (main 0c58ca06), both `-DCH395_WARNINGS_AS_ERRORS=ON`.
Script: `468-X-a056-check-m4.sh`; the full job log is here.
1. ctest (branch), and the mpicount test (`make -C bench/mpicount test`).
2. Bitwise: 40 steps on 4 ranks, `restart.bin` branch vs main with `cmp`, on c1 40×50×48 (v7 keys), d1 60×50×48 (v7 + `momentum.reciprocal`)
   and 240×50×192 (v7 keys + `run.dims=auto` and the node alpha / beta). The restart header was checked: every key present, no `.tmp` left.
3. Timing: 240×50×192 on 4 ranks, P-cores 0–3, v7 keys, 305 steps (the final save inside the timed loop, as in the cards' runs). ABBA ×3,
   so 6 runs per build.
4. mpicount: main's binary with the main and the branch library, 240×50×192 on 4 ranks, v7 keys, 20 + 5 steps. Also pimpleFoam x16 on
   4 ranks with the branch library.

**Result.**
- ctest 13/13 passed (including `solver_robustness`). The mpicount test passed.
- `restart.bin` is **IDENTICAL**, branch vs main, on c1, d1 and the 240×50×192 mesh.
- Timing: branch 126.577 ms/step (n = 6, 126.395–126.807), main 126.460 (126.409–127.079), branch/main **1.0009**. The I/O per run is
  +13 ms (the checksum and the flush of the final save).
- mpicount, per rank (the process grid is 1×1×4: `run.dims=auto` on one desktop):

| call | old library | new library |
|---|---|---|
| Isend / Irecv calls | 11364 | 10850 (−514, −4.5 %) |
| Isend / Irecv bytes | 308,841,000 | 287,069,000 (−7.0 %) |
| Self_send / Self_recv calls (bytes) | — | 514 (21,772,800) |
| Gather bytes | 1,596,000 | 798,004 |
| Scatter bytes | 1,596,000 | 798,000 |
| Allreduce, Bcast, Barrier, Waitall | unchanged | unchanged |

  pimpleFoam x16 on 4 ranks with the new library: Self_send 0, Null_p2p 0, Isend 27069. Its counts do not change.
- Where the self-messages come from, and which records change: `self-null-analysis.md`. In short, it is the momentum halo's x
  exchange when px = 1: 20 per step, plus start-up. Every ours mpicount record on a 1×1×N grid (the desktop auto grid) or at np 1
  counted them as network messages. The OpenFOAM records are unaffected. For A-055: check whether any model calibration fitted from
  those counts included them.

**Verdict.** The pre-registered expectations hold: bitwise identical, ctest passes, the cost is within noise. One desk expectation was wrong:
x16 on 4 ranks does have self-messages, because the auto grid is 1×1×4, not 2×1×2. PR #170 → ready for review.
