# Run: a034-wale-simd-lab-12900k-4 (A-034: WALE by rows under omp simd; FAILED the bitwise criterion, fast)

**Question.** WALE (`updateNut`, timer `sgs`) costs a flat 19 ns/cell/step at every size and rank count, so it is compute-bound and its
loop is scalar. Does a per-row `omp simd` version, in `channel_sgs.cpp` built with `-fno-math-errno`, give the same bits and the
pre-registered speed?

Pre-registered in A-034, before any timing:
- `sgs` −45 to −65 % at every point;
- step −2.5 to −4.5 % at every point;
- **bitwise identity only; "Rejected if any path differs".**

**Setup.**
- Lab-4 job 183 (`183-X-a034-m4.sh`, log `job-183.log`).
- Build: branch `aniruddh/A-034-wale-simd` 0dbf183 (off main 700e5ec), `-Werror`.
- One binary: T0 = `sgs.wale_simd=false` (the scalar loop, as main), T1 = `true`.
- Identity: `restart.bin` after 100 steps from the scorecard restart, off vs on, on 5 paths:
  - mg mixed at np 1 and np 4;
  - mg FP64 at np 4;
  - FFT at np 4;
  - mg + `last` at np 4.
- Timing: T0/T1 interleaved × 3, as A-031 / A-032. Points: x16 np 4 (60/10), x16 np 1 (40/5), x4 np 4 (150/10), stock np 4 (400/20).

**Result.**
- **Identity FAILS.** `restart.bin` differs on all 5 paths, and in ctest's new `restart_test.sh` block (12 steps, np 1 and 4), so ctest
  shows 11/12. The difference is rounding, not a logic error. In the 12-step np 1 pair (40x50x30), 85–100 % of cells differ, by
  ≤ 3.6e-16 absolute in $u$, $v$, $w$ (relative to the field maxima: 1.5e-15, 2.4e-15, 2.9e-15) and 5.5e-14 relative in $p$.
- **Timing** (median of 3; spread = (max − min)/median):

| point | T0 ms/step (spread) | T1 ms/step (spread) | step T1/T0 | `sgs` T0 → T1 ms | `sgs` T1/T0 |
|---|---|---|---|---|---|
| x16 np 4 | 514.97 (0.1 %) | 495.34 (0.1 %) | 0.962 | 31.30 → 11.75 | 0.375 |
| x16 np 1 | 1113.21 (0.4 %) | 1038.80 (0.2 %) | 0.933 | 122.41 → 45.55 | 0.372 |
| x4 np 4 | 125.94 (0.2 %) | 121.12 (0.2 %) | 0.962 | 7.85 → 2.95 | 0.376 |
| stock np 4 | 32.35 (0.7 %) | 31.20 (0.4 %) | 0.964 | 1.98 → 0.79 | 0.401 |

**Reading.**
- **By its pre-registered rule A-034 is REJECTED as a bitwise change.** Its speed is as predicted:
  - `sgs` −60 to −63 % (predicted −45 to −65 %);
  - step −3.6 to −3.8 % at np 4 (predicted −2.5 to −4.5 %);
  - −6.7 % at x16 np 1, above the range. WALE's share of the step is larger at np 1 (11 %): the bandwidth-bound parts cost less per cell
    there, while WALE costs the same. So my "same share at every point" was wrong.
- **Why the bits differ.** The vectorised loop rounds some operations differently from the scalar one. The prime suspect is FMA
  contraction: GCC's C++ default is `-ffp-contract=fast`, and which product of an `a*b + c*d` gets fused can differ between the vector
  and scalar code.
  - `rhs` (A-005) vectorised and stayed bitwise, so this is not general. The diagnostic below tests it.
- **What follows.** The speed-up is real at every point (−3.6 % at the weak block, −6.7 % at np 1), and compute-bound kernels gain more
  with wider vectors at the target. A rounding-level change cannot be checked bitwise. It needs ADR-0003's accuracy gate, like any
  numerics change: a new task with its own pre-registration. It is not in v6, which stays bitwise.
