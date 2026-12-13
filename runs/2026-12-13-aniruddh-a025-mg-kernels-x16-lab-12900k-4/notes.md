# Run: a025-mg-kernels-x16-lab-12900k-4 (where the multigrid solve's time goes out of cache, mixed vs FP64, with A-005 in the build)

**Question:** A-020's per-kernel split (`a020-mg-kernels-lab-12900k-2`) was measured in cache (stock mesh, np 5, FP64). The weak problem
holds 1.64 M cells per rank, and the default is now mixed precision (ADR-0009 amendment 2). Where does that solve's time go, and what is
the next lever?

**Setup:** lab-4 queue job 167 (`167-X-a025-mgk-m4.sh`, `job-167.log`).
- Build: `results/build-a025` on lab-4, candidate a43b709. Its `solvers/` tree is identical to main 665ced3's (b252320).
- Case: x16 (60x76x90 per box, 240×76×360), 60 steps from laminar, 10 warm-up, `time.cfl` 1.0.
- Multigrid at ADR-0009's operating point (2 fixed V(2,1) cycles, guess zero) with `poisson.mg_timers=true`. Diagnostic: the timers cost
  about 3.6 % (A-020), so these runs are not timed for any claim.
- np 4 (`run.dims auto` = 2x1x2) and np 1, mixed and double, interleaved × 3. The values are medians over the 3 repeats of each kernel's
  max over ranks, summed over the run.

**Result** (`table.md`; share of the solve in brackets):

| kernel | np 4 mixed | np 4 double | np 1 mixed | np 1 double |
|---|---|---|---|---|
| smooth | 6.20 s (36 %) | 14.92 s (56 %) | 11.87 s (47 %) | 20.31 s (61 %) |
| residual | 3.98 s (23 %) | 3.24 s (12 %) | 4.83 s (19 %) | 4.44 s (13 %) |
| other | 4.52 s (26 %) | 2.26 s (8 %) | 5.15 s (21 %) | 2.47 s (7 %) |
| ghosts | 2.18 s (13 %) | 1.46 s (5 %) | 0.52 s (2 %) | 0.83 s (3 %) |
| prolong | 1.54 s (9 %) | 3.44 s (13 %) | 1.14 s (5 %) | 2.51 s (8 %) |
| restrict | 1.27 s (7 %) | 2.63 s (10 %) | 1.48 s (6 %) | 2.56 s (8 %) |
| coarse | 0.01 s (0 %) | 0.01 s (0 %) | 0.01 s (0 %) | 0.01 s (0 %) |
| **solve** | **17.26 s** | **26.73 s** | **25.04 s** | **33.13 s** |

Spread of the solve over the 3 repeats: np 4 mixed 5.5 %, the others ≤ 0.6 %.

**Reading:**
- **FP32 cycles halve the smoothing and the transfers**, as expected for bandwidth-bound kernels: np 4 smooth 14.9 → 6.2 s, prolong
  3.4 → 1.5 s, restrict 2.6 → 1.3 s.
- **What is left is the FP64 outer loop**, i.e. `other` plus the fine-level FP64 residual: 49 % of the mixed solve at np 4.
  - `other` covers `PoissonMG::solve` outside the V-cycle. That is the rhs copy, the zero fill of $\phi$, the FP64 → FP32 conversion of
    the first cycle's rhs, the FP32 zero fill of the correction (per cycle), $\phi$ += $e$ (per cycle), and the final shift and copy.
    These are full-array passes, and mixed precision adds four of them to FP64's.
- **Next lever (A-026):** fuse these passes. Bitwise-identical candidates:
  - convert into the FP32 rhs inside the rhs copy;
  - assign instead of fill + add in the first cycle;
  - fold the last cycle's $\phi$ += $e$ into the final shift and copy.
  - Expected: about 40 % of `other`, i.e. ~10 % of the mixed solve and ~4–5 % of the step at x16 np 4. That is an estimate, to be
    measured.
- **Ghosts at np 4 mixed** (2.18 s against FP64's 1.46 s, with half the bytes) are probably waiting for the slowest rank: the timer
  includes the wait. This run's 5.5 % spread is consistent with that. Not chased here.
