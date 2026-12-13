# Run: item3-fp32-coarse-shift-probe (external review ITEM 3: FP32 multigrid levels at the weak problem's coarse spacing)

**Question.** Does the mixed multigrid (FP32 cycles; `bj = T(b_[j] + diag)` rounded to FP32) lose the x-z shift on coarse levels at
large p, and does that break convergence? Pre-registered in `prereg.md` (sent to orch before the job).

**Desk (`shift_loss.py`, `shift_loss.txt`; laptop, no solver run).** The weak problem as in the spec is 4 stock boxes per rank, square in
boxes, so $L_x = 8\sqrt{p}$ and $L_z = 4\sqrt{p}$. With PoissonMG's coarsening rule, an FP32 level first loses a row's shift at
**p = 1504.1 for Ny 50**, the review's number exactly, and at p = 633 for Ny 76.

**Probe (lab-2 job 451, untimed).**
- main 52785b5, Release. `probe_mg_fp32.cpp` linked against its `chan_solver`.
- Emulated weak problem 320×Ny×384 (8×8 boxes of 40×48) with $L_x = 8\sqrt{p}$, $L_z = 4\sqrt{p}$, np 4 on 2×1×2.
- rhs = L(noise), test_mg's.
- FP64 and mixed, V(2,1), zero guess. Relative residual (FP64) after 1..10 cycles.

| Ny | p | FP64 2-cycle | mixed 2-cycle | mixed / FP64 | FP64 10-cycle | mixed 10-cycle | first cycle where mixed's factor > 1.5× FP64's |
|---|---|---|---|---|---|---|---|
| 50 | 16 | 9.823e-05 | 9.823e-05 | 1.000 | 1.08e-11 | 1.08e-11 | - |
| 50 | 1000 | 7.871e-07 | 7.870e-07 | 1.000 | 1.63e-13 | 1.63e-13 | - |
| 50 | 1504 | 4.997e-07 | 4.997e-07 | 1.000 | 1.08e-13 | 1.08e-13 | - |
| 50 | 10000 | 6.549e-08 | 6.548e-08 | 1.000 | 1.63e-14 | 1.62e-14 | - |
| 50 | 100000 | 6.543e-09 | 6.558e-09 | 1.002 | 1.63e-15 | 3.80e-12 | 5 |
| 50 | 1000000 | 6.544e-10 | 1.677e-07 | **256** | 1.98e-16 | **3.20e+10** | 2 |
| 76 | 16 | 3.547e-05 | 3.547e-05 | 1.000 | 3.89e-12 | 3.89e-12 | - |
| 76 | 1000 | 2.735e-07 | 2.735e-07 | 1.000 | 5.52e-14 | 5.53e-14 | - |
| 76 | 1504 | 1.737e-07 | 1.737e-07 | 1.000 | 3.67e-14 | 3.68e-14 | - |
| 76 | 10000 | 2.283e-08 | 2.284e-08 | 1.000 | 5.53e-15 | 5.93e-15 | - |
| 76 | 100000 | 2.281e-09 | 2.310e-09 | 1.013 | 5.64e-16 | 1.86e-13 | 5 |
| 76 | 1000000 | 2.281e-10 | 3.036e-07 | **1331** | 1.28e-16 | **5.59e+07** | 2 |

**Verdict by the pre-registered rule: CONFIRMED.** At p = 1e6 mixed's 2-cycle residual is 256× (Ny 50) and 1331× (Ny 76) FP64's,
above the 2× rule, and further cycles diverge (×90–120 per cycle).
- At p = 1e5 the 2-cycle residual still matches FP64 (1.002 / 1.013), but mixed stalls from cycle 5 (10-cycle 3.8e-12 against 1.6e-15).
  This is the onset.
- At p ≤ 1e4 mixed equals FP64 to 3–4 digits, the p = 16 control included.
- **The review's magnitudes are not reproduced** (2-cycle 0.10 at 1e4 and 7.6 at 1e5 predicted). With this rhs, rows are lost from
  p ≈ 1.5e3 but convergence degrades only at 1e5–1e6. Few rows are lost below that, and they are wall rows where the y coupling dominates.
- **Caveat:** the white-noise rhs makes the 2-cycle residuals tiny (1e-4 to 1e-10). When the x-z coupling is weak, the y-line smoother is
  nearly an exact solver for such an rhs. An rhs with more energy in large-scale x-z modes leans harder on the coarse levels, so it could
  show the onset at smaller p. That is not tested here.

**Consequence (orch's ITEM 3 plan):** a code PR that runs in FP64 the levels whose $\min_j |diag/b_j|$ falls below a safe threshold. It
must be bitwise identical on the scorecard meshes, where no level is near the threshold. The v10 projections carry a note until v11:
at p ≳ 1e5 the mixed multigrid as built does not converge at the weak problem's coarse spacing.
