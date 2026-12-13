# A-040 step 1: same-stage previous-step guess for the multigrid pressure solve: REJECTED

**Task rule (pre-registered in A-040).** Reject if the median $\lVert r - L g\rVert / \lVert r\rVert$ of the same-stage previous-step guess is above 0.12, the contraction of one cold V(2,1) cycle (A-015). A warm single cycle could then not reach two cold ones.

## Setup
- **Code.** Branch `aniruddh/A-040-probe`, commit 6d10881. Key `poisson.mg_probe`.
- **What the probe does.** Before each cold stage solve, it takes the residual of the kept guesses. The results are bitwise unchanged. test_mg 3g checks the ratios against the 2-cycle residual exactly, on 10 layouts. restart_test mg-probe passes. ctest 12/12 on d1.
- **Field.** Developed v7 field: the end of the a037 C1-395b window run (t = 8039, step 28454).
- **Recipe.** v7: 40x50x48 mesh, multigrid with a zero guess, 2 fixed mixed V(2,1) cycles, CFL 1, np 4 (1x1x4).
- **Run.** 400 steps, d1 job 375, 2026-12-13 13:57 UTC. The flow is turbulent: $u_\tau$ fluctuates around 0.0079.

## Result (mg_probe.csv, 1197 solves with a same-stage guess)
Ratios are $\lVert r - L g\rVert / \lVert r\rVert$.

| guess $g$ | median | q25–q75 | stage 0 / 1 / 2 (median) |
|---|---|---|---|
| same stage, a step earlier | **0.547** | 0.510–0.811 | 0.856 / 0.518 / 0.528 |
| the same, best-scaled | 0.523 | 0.495–0.743 | 0.772 / 0.501 / 0.509 |
| previous solve (`mg_guess previous`) | 2.91 | 0.93–4.17 | 4.30 / 0.93 / 2.91 |
| previous solve, best-scaled (the floor of `scaled`) | 0.810 | 0.254–0.828 | 0.827 / 0.818 / 0.246 |

**Checks:**
- **Stationary:** the median of the first 300 and of the last 300 solves are both 0.546.
- **Range:** the smallest ratio is 0.411, and no solve came below 0.12.

**Verdict: REJECT.**
- The best guess removes about half of the residual, against the 0.12 of one cold cycle.
- One warm cycle would leave about 0.55 × 0.12 ≈ 0.066 of the residual, against 0.12² ≈ 0.014 for v7's two cold cycles. The A-012/ADR-0009 history says that one cycle too few shifts the statistics.
- This confirms A-012: the previous-stage increment is worse than zero, 2.9× the residual.

**Reading.**
- The stage increments are corrections to the splitting error, and they decorrelate within a step: stage 0 against stage 0 of the last step gives 0.86.
- Warm-starting the increment does not pay. Reducing the increment itself is a different lever, the pressure guess of O-016 (`time.pressure_guess extrapolated`), and it is not part of this task.

The probe code stays on its branch (a diagnostic for a rejected idea); this record carries its commit.
