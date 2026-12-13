# Run: a053-mg-e1-fp32 (A-053: the first multigrid cycle's correction kept in FP32, `poisson.mg_e1_fp32`, bitwise)

**Question.** At the operating point (mixed, zero guess, tol 0, 2 fixed cycles), does keeping cycle 1's correction $e_1$ in FP32
(no FP64 $\phi = 0 + e_1$ pass; the cycle-2 residual and the final pass read $0 + e_1$) give the same results bitwise, and cut the x16
np 4 step as pre-registered (task A-053: solve −7..−16 %, step −3..−7 %; C1 within ±1 %)?

**Why this lever (measured first).** lab-4 job 448 (`split/`, c80c439 with all four opt-in levers, `poisson.mg_timers`, np 4, 3 repeats):
at x16 240×50×192 the multigrid solve is 41.7 ms per step. Its kernel shares (median of 3) are other 0.405, smooth 0.321, residual 0.201,
ghosts 0.040, prolong 0.030, restrict 0.003, coarse 0.001. `kOther` is the driver's full-array passes (the divergence rows, rhs copies,
zero fills, $\phi = 0 + e_1$, the final shift and copy) plus one all-reduce, 16.9 ms per step. At C1 it is 6 % of the solve (in cache).
These runs are timer-instrumented (about 3.6 % overhead), so they are not timing evidence.

**Setup (lab-4 job 449).**
- Builds: branch 96f2b99 (on main 52785b5) and main 52785b5, Release, `-DCH395_WARNINGS_AS_ERRORS=ON`.
- Full ctest on the branch.
- restart.bin after 40 steps (C1 np 4): branch default vs main; key off vs main; all four levers on vs main; all four levers, key on vs off.
- Timing: np 4 on P-cores 0–3, OMP 1. All arms use the v8 keys plus `momentum.reciprocal`, `projection.reciprocal`,
  `momentum.tendency_fp32` and `momentum.fused_stage`. Arm e = key on (the default); arm o = `poisson.mg_e1_fp32=false`.
- Order e o o e × 3 (6 runs per arm) at x16 240×50×192 (run.dims auto, node α/β; 300 + 5 steps) and at C1 40×50×48 (1505 + 5).

**Results.**
- **Bitwise:** ctest 12/12. test_mg 3k (16 mixed modes, two solves per solver) passes on all 9 decompositions, 1–8 ranks: largest
  difference 0, the same exchange count, and fewer halo bytes wherever there are MPI neighbours (e.g. 8 ranks 4×1×2: 73,932,800 vs
  76,467,200). restart.bin is **IDENTICAL** in all four comparisons.
- **Timing** (medians of 6; `449-X-a053-check-m4.log`):

  | size | arm | ms/step (range, spread) | solve ms | poisson ms | halo B/step |
  |---|---|---|---|---|---|
  | x16 | e (on) | 92.913 (92.574–93.104, 0.6 %) | 37.973 | 57.306 | 11,946,941 |
  | x16 | o (off) | 96.036 (95.687–96.094, 0.4 %) | 41.099 | 60.335 | 12,237,341 |
  | C1 | e (on) | 3.647 (3.613–3.737, 3.4 %) | 2.221 | 2.578 | 2,783,212 |
  | C1 | o (off) | 3.658 (3.605–3.740, 3.7 %) | 2.224 | 2.580 | 2,833,612 |

  x16: step ×0.9675 (**−3.25 %**), solve ×0.9239 (**−7.6 %**), poisson ×0.9498. The two arms' ranges do not overlap. The 3.12 ms per step
  saved is all in the solve (3.13 ms). C1: step ×0.9969, solve ×0.9983, within noise.
- **Against the prediction:** step −3.25 % (band −3..−7 %) and solve −7.6 % (band −7..−16 %) are both inside their bands, at the slow
  edge. The ms band (3.5–7.4 ms per step) missed slightly, by 0.4 ms, on the slow side, as A-046 and A-051 did. C1 within ±1 % as
  predicted.

**Verdict: adopted** by the pre-registered rule: bitwise identical, and the x16 step improves beyond the noise. Default on (key
`poisson.mg_e1_fp32`, false = as before). It changes no result, so no accuracy runs are needed. This is a component effect, not a speedup.
