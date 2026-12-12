# Run: a005-rhs-simd-lab-12900k-2 (A-005: Channel::rhs per row, u/v/w in separate omp simd loops)

**What:** queue jobs 331 (build, ctest, vectorisation report, identity, timing), 332–335 (vectorisation diagnosis) and 336 (probe) on
`aniruddh-lab-12900k-2` (lab-2). Scripts `33[1-6]-X-*.sh`, logs `job-33[1-6].log`. Run directories keep `run.json`, `log.txt` and `restart.txt` (stdout and profiles dropped for size).
- **A** = `results/build-a023b`: main + A-023. Its `channel.cpp` is identical to main's.
- **B** = 85c83c8 on `aniruddh/A-005-rhs-simd` (922b96d + `chan_solver` linking OpenMP), built with `-Werror`.
- **C** = B built with `-fno-math-errno` (config only).
- ctest is 12/12 for B and for C.

**Identity:** 100 steps from the scorecard restart (FFT), at np 1 and np 4. `restart.bin` of B and of C is **IDENTICAL** (`cmp`) to A's
in all 4 comparisons (`job-331.log`).

**Timing** (`ab.md`, from `ab.py`). Medians of 3 interleaved repeats (A, B, C, A, ...), max over ranks, P-cores pinned, FFT pressure:

| case | momentum ms/step A → B | step ms/step A → B |
|---|---|---|
| stock 60x76x90, np 1 (from the restart, 300 steps) | 52.44 → 35.53 (−32.2 %) | 98.37 → 81.54 (−17.1 %) |
| stock 60x76x90, np 5 (1x1x5) | 12.31 → 8.69 (−29.4 %) | 27.91 → 24.21 (−13.3 %) |
| x4 120x76x180, np 1 (from laminar, 80 steps) | 212.42 → 143.66 (−32.4 %) | 415.64 → 346.54 (−16.6 %) |

- The spreads (min–max) are ≤ 0.3 % of the median, far below the effect.
- `sgs` (WALE) and `poisson` do not change. C equals B within the spread, so `-fno-math-errno` buys nothing measurable: WALE's loop
  still does not vectorise (job 332).

**Per cell** (`momentum` = rhs + RK update, per cell per RK stage, np 1):

| size | A | B |
|---|---|---|
| stock, 410,400 cells | 42.6 ns | 28.9 ns |
| x4, 1,641,600 cells (working set ~180 MB) | 43.1 ns | 29.2 ns |

The cost per cell is the same at both sizes before and after the change. So the kernel is compute-bound, not bytes-bound, and fusing it
with the RK update (card `fused-rk-stage-kernel`, the original A-005 plan) has little traffic to save.

**Vectorisation, and the third loop** (jobs 332–336):
- **What GCC reports for B:** "vectorized 2 loops in function" `Channel::rhs`, the $u$ and $v$ loops (job 333's dump: the data references
  of each analysed loop). The third, $w$, fails with "latch block not empty / bad loop form".
- **Reordering** ($w$ before $v$; D = 943e20b, job 334): still 2 loops, identical results, same timing. Dropped.
- **Flag sweep** (job 335, compile only): `-fno-tree-pre`, `-fno-tree-loop-distribute-patterns` and `-fno-thread-jumps` each give 3 loops;
  `-fno-tree-ch` gives 0. So it is GCC's PRE (or jump threading) that leaves the $w$ loop scalar.
- **Probe** (job 336; E = B + `-fno-tree-pre`, F = B + `-fno-thread-jumps`, both for the whole build; `ab3.md`, from `ab3.py`):
  - E: 3 loops, `restart.bin` IDENTICAL to A at np 1 and np 4. `momentum` 52.53 → 27.26 ms/step at np 1 (−48.1 %), 12.35 → 7.03 at
    np 5 (−43.1 %), 212.35 → 111.38 at x4 (−47.5 %).
  - But `sgs` (WALE) is slower in E: 7.67 → 9.51 (+24 %). So the flag belongs on `rhs` alone. A follow-up commit moves `rhs` to its own
    file with the flag under GCC only; that is checked in its own record.
  - F: 3 loops reported but no timing gain (`momentum` as B), and ctest fails `solver_m2`. Rejected.
- E and F are probes, not candidate builds.

**Caveats:**
- One desktop (lab-2, i9-12900K, P-cores, AVX2).
- The gain comes from SIMD width, so on AVX-512 or SVE nodes it should be at least as large. That is an inference, not measured.
