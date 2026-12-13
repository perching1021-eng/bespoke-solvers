# A-039 stage 1: coarse correction interpolated into the fine ghosts (bitwise, mpicount counts)

**Question.** Does `MgOptions::ghostInterp` (key `poisson.mg_ghost_interp`), which skips the first post-smoothing exchange per coarsened level visit, give results bitwise identical to exchanging? How many messages per step does it remove (mpicount)?

**Commits.** Branch `aniruddh/A-039-ghost-interp`:
- 8ec31a7: the feature;
- eafba8e: the interpolation as `std::fma(w1, a, w2 b)` (`lerp2`);
- d145c57: test 3g's exact accounting (`ghostSkips()`).

**Machines.** lab-2 and lab-4: i9-12900K, GCC 15.2, Open MPI, Release, warnings as errors. Builds:
- native (`-march=native`, hardware FMA);
- generic x86-64 (`CH395_NATIVE=OFF`, lab-4: `std::fma` in software).

## Jobs (logs in `lab-2/job-logs.txt`, `lab-4/job-logs.txt`)
| Job | Commit, machine | Result |
|---|---|---|
| 358 | 8ec31a7, lab-2 | **not bitwise**: test 3g 1.1e-12 (1 rank), 1.4e-8 (2x1x2); solver restart.bin identical on 1x1x4, differs on x16 2x1x4 |
| 359 | 8ec31a7 + `-ffp-contract=off`, lab-2 | x16 2x1x4 restart.bin identical. `objdump`: 57 FMA instructions in `prolongFrom` with the default build, 0 with contract-off. Cause: GCC's C++ default `-ffp-contract=fast` contracts `w1*a + w2*b` differently in the vectorised interior and the scalar ghost copy |
| 360, 361 | eafba8e, lab-2 native; lab-4 native + generic | test 3g difference 0 on every layout and mode; solver identical on every layout that ran. Explicit-layout runs did not start (my dims format). Test 3g's "fewer exchanges on every rank" clause failed on ranks fed only by agglomeration |
| 362, 363 | d145c57, lab-2 native; lab-4 native + generic | **ctest 12/12** (both machines, native); m2 tests pass (generic); test 3g PASS on all 10 multigrid layouts; solver **restart.bin IDENTICAL** gi 1 vs 0 on stock np 4 (1x1x4, 2x1x2), x16 np 4 (1x1x4), x16 np 8 (2x1x4, 4x1x2), both builds |

Solver runs: v7 keys (mg, zero guess, 2 fixed V(2,1) cycles, mixed precision), 40 steps from laminar, `time.cfl` 1.0. Restart files compared with `cmp`.

## Test 3g (lab-2 native, d145c57; `lab-2/test3g.txt`, lab-4 the same in `lab-4/test3g.txt`)
Six modes: FP64/mixed × fused/two-pass, plus W-cycles. Each runs 2 fixed cycles from zero, then 2 warm solves to 1e-8. Largest difference **0** on all 10 layouts. On every rank, exchange calls drop by exactly `ghostSkips()`.

| Layout | Rank 0 exchanges, without → with | Skipped on all ranks |
|---|---|---|
| 1x1x1 (2 meshes) | 0 → 0 | 0 |
| 1x1x2, 1x1x6, 4x1x2 (40x50x30) | equal | 0: every level with MPI neighbours is fed by agglomeration |
| 1x1x3 | 1806 → 1698 | 324 |
| 1x1x5 (60x76x90) | 5054 → 4378 | 3380 |
| 2x1x3 (60x76x90) | 2750 → 2538 | 1272 |
| 2x1x2 | 3318 → 3174 | 288 |
| 2x1x3 | 3318 → 3210 | 648 |

## mpicount (lab-2 native, d145c57; `lab-2/native-run-mpc-*-per-step.json`)
x16 (160x50x192), np 8. Per rank (mean) per step, as the 40-step run minus the 20-step run (setup cancels), divided by 20:

| Grid | Isend (= Irecv) | Waitall | p2p bytes | Allreduce / Gather / Scatter |
|---|---|---|---|---|
| 2x1x4 (auto) | 952 → **856 (−10.1 %)** | 474 → 426 (−10.1 %) | 7.97 → 7.21 MB (−9.6 %) | 7 / 9 / 9, unchanged |
| 4x1x2 | 952 → **856 (−10.1 %)** | 474 → 426 (−10.1 %) | 7.73 → 7.02 MB (−9.2 %) | 7 / 9 / 9, unchanged |

The solver's own `halo_exchanges_per_step` (run.json, job 358) shows the same: x16 np 4 259.1 → 235.1, np 8 259.1 → 235.1, stock np 4 175.1 → 163.1.

**Conclusion.**
- Stage 1 is bitwise identical once the interpolation's rounding is explicit, on two machines and two builds (hardware and software FMA). It removes 10.1 % of point-to-point messages and 9–10 % of halo bytes per step at x16 np 8.
- The model's upper bound for stage 1 is 1/8 of the multigrid exchanges, on levels fed by coarsened levels. Collectives are unchanged.
- No timing here; the perf A/B is separate.

**Lesson.** "Bitwise by construction" across vector and scalar copies of the same expression needs explicit rounding (`std::fma`). The same source expression is not enough under `-ffp-contract=fast`.
