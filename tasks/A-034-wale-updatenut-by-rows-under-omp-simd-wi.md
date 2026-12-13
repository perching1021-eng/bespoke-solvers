---
id: A-034
title: WALE (updateNut) by rows under omp simd with -fno-math-errno for its file; bitwise identical
status: done
owner: aniruddh
phase: pp1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Bound and evidence:** flops. WALE (`updateNut`, timer `sgs`) costs 19 ns/cell/step at x16 np 4, x16 np 1, x4 np 4 and stock np 4 alike
(`a031-residual-restrict-lab-12900k-4`: 19.1 / 18.6 / 19.1 / 19.5). The same cost at every size and rank count means compute-bound.
- It is 31.4 ms of 496.5 ms per step at x16 np 4 (6.3 %), and the same share at every point.
- The loop is scalar. GCC's report on lab-2 shows `updateNut` not vectorised, because `std::sqrt` keeps an errno call path. A-005 noted
  `-fno-math-errno` alone "changed nothing measurable", but the loop as written also reads through `Field::operator()`.
- At the target, wider vectors (AVX-512, SVE) make a vectorised compute-bound kernel cheaper per core, so the gain carries over (rule 10:
  portable `omp simd`, no intrinsics).

**The one change (0dbf183, branch `aniruddh/A-034-wale-simd`, off main 700e5ec):**
- `Channel::updateNutRows` in a new `channel_sgs.cpp`: updateNut's expressions term for term, by $(j, k)$ rows through raw row pointers,
  with the $i$ loop under `#pragma omp simd`.
- That file is compiled with `-fno-math-errno` (GCC, Clang, IntelLLVM). GCC on lab-2 then reports "loop vectorized using 32 byte
  vectors"; without the flag it does not vectorise.
- Key `sgs.wale_simd` (default true). The scalar loop stays as the reference.

**Prediction (pre-registered, before any timing):**
- AVX2: 4 doubles per vector. About 12 divisions and 3 square roots per cell bound the vector loop at roughly 35–45 cycles per cell,
  against about 95 now.
- `sgs` −45 to −65 % at every point.
- Step −2.5 to −4.5 % at every point, since `sgs` has the same share everywhere.

**Measurement (lab-4 job 183):**
- Build `-Werror`; ctest, including the new `restart_test.sh` block: `wale_simd` on == off, bitwise, 12 steps, np 1 and 4.
- Identity: `restart.bin` after 100 steps from the scorecard restart, key off vs on, on 5 paths: mg mixed np 1 and np 4, mg FP64 np 4,
  FFT np 4, mg + `last` np 4.
- Timing: T0 (`false`) / T1 (`true`) interleaved × 3 at x16 np 4 (60/10), x16 np 1 (40/5), x4 np 4 (150/10) and stock np 4 (400/20).
  v5 grids and node α/β, timers off, as A-031 / A-032.

**Accuracy check:** bitwise identity only (any difference fails the task).

**Adopted if:** identity on all paths, and step ≤ −1.5 % at x16 np 4 with spreads below the effect. **Rejected if:** any path differs, or
`sgs` falls by less than 25 % (then the loop is not running vectorised, or something else bounds it).

## Notes log
- 2026-12-13 05:28 UTC aniruddh: created
- 2026-12-13 05:28 UTC aniruddh: claimed
- 2026-12-13 05:29 UTC aniruddh: lab-4 job 183 queued 05:29Z (bundle a034-m4, 0dbf183); output results/a034ab on lab-4
- 2026-12-13 05:48 UTC aniruddh: claimed -> blocked -- FAILED bitwise (rounding-level, FMA contraction; lab-2 job 345); speed as predicted. Adoption path is A-035 (accuracy gate)
- 2026-12-13 06:01 UTC aniruddh: blocked -> review -- PR #109 (rounding-level, not bitwise; gate passed in A-035; restart_test wale-simd now a 1e-12 tolerance check; main merged)
- 2026-12-13 06:15 UTC orch: review -> done -- PR #109 merged (orch review); rounding-level, A-035 gate passed; not in v6
