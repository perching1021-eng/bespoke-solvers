# Run: a005-rhs-split-lab-12900k-4 (A-005 final form: Channel::rhs in channel_rhs.cpp with -fno-tree-pre under GCC; -fopenmp-simd)

**What:** two queue jobs.
- **Lab-4 job 165** (`aniruddh-lab-12900k-4`; `165-X-a005h-m4.sh`, `job-165.log`, outputs `a005ab5/`):
  - **H** = 8cdb1eb on `aniruddh/A-005-rhs-simd`: `rhs` moved verbatim to `channel_rhs.cpp`, that file compiled with `-fno-tree-pre`
    (GCC 15.2 only), and `chan_solver` with `-fopenmp-simd` instead of linking OpenMP. Built `-Werror`, ctest 12/12.
  - **A** = main 228e534 (`results/build-main228e`).
  - Loop counts: `channel_rhs.cpp` reports "vectorized 3 loops in function" (`rhs`). `channel.cpp`'s functions are as before.
  - Identity: 100 steps from the scorecard restart (FFT), np 1 and np 4. `restart.bin` of H is **IDENTICAL** to A's.
  - Timing: A and H interleaved × 3, the cases of jobs 331 and 336 (`ab5.md` from `ab5.py`).
- **Lab-2 job 337** (`aniruddh-lab-12900k-2`; `337-X-a005g-m2.sh`, `job-337.log`, outputs `a005ab4/`):
  - **G** = 088d813, the `-fopenmp-simd` change alone.
  - ctest 12/12, IDENTICAL to A. Timing A/B/G (`ab4.md`): G = B within the spread, so `-fopenmp-simd` honours the pragmas as linking
    OpenMP did.

**Result** (lab-4, medians of 3, ms/step, max over ranks):

| case | `momentum` A → H | step A → H | `sgs` A → H |
|---|---|---|---|
| stock np 1 | 52.47 → 27.30 (**−48.0 %**) | 98.26 → 73.17 (−25.5 %) | 7.70 → 7.68 |
| stock np 5 (1x1x5) | 12.28 → 6.99 (**−43.1 %**) | 27.60 → 22.39 (−18.9 %) | 1.62 → 1.63 |
| x4 np 1 | 212.10 → 111.52 (**−47.4 %**) | 415.10 → 314.23 (−24.3 %) | 30.54 → 30.59 |

- **Per cell:** `momentum` goes from 42.6 to 22.2 ns per cell per stage at stock, and from 43.1 to 22.6 at x4. It is still the same at both
  sizes, so the kernel is still compute-bound.
- **WALE:** `sgs` is unchanged. The whole-build `-fno-tree-pre` probe (E, `a005-rhs-simd-lab-12900k-2`) slowed it by 24 %, which is why
  the flag is scoped to one file.
- **Other compilers** do not get the flag. With GCC's PRE on, 2 of the 3 loops vectorise: `momentum` −32 % (B,
  `a005-rhs-simd-lab-12900k-2`).

**Caveats:** one desktop per job (lab-4 for H, lab-2 for G and B; the A timings agree within 0.5 % across the two). The gain comes from
SIMD width (AVX2 here); on AVX-512 or SVE it should be at least as large. That is an inference, not measured.
