# Run: a017-shapes-m60x76x90-lab-12900k-2 (A-017: does another multigrid cycle shape reach the 2-cycle residual for less?)

**Question:** at the operating point (2 fixed V(2,1) cycles per solve, $F$ 1.32: ADR-0009 amendment, #75), does a config-only cycle shape
reach the same residual at a lower $F$? Orch's lever 1 (2026-12-12 19:58Z). Shapes: V(1,1)×2, V(1,2)×2, W(1,1)×1, W(2,1)×1 against
V(2,1)×2; V(2,1)×1 for context.

**Setup:** `aniruddh-lab-12900k-2` (lab-2), queue job 318b-X (`job-318b-m2.sh`, `job-318b.log`), A-015 build 9ac6742 (the v3 runs'
build), cmake Release. 60x76x90 from the scorecard restart (o009 s1), `time.cfl 1`, `all`, np 5 (1 x 1 x 5, `--bind-to core
--map-by core`, one rank per P-core), `OMP_NUM_THREADS=1`, guess zero.
- Timing: 300 steps (20 warm-up), `mg_tol 0` (fixed count), 3 repeats interleaved (FFT, then every shape, three times).
  $F$ = `poisson_solve` timer / FFT's in the same repeat.
- Residual: one 100-step run per shape at `mg_tol 1e-14` with the same cap: every solve runs its cycles and computes the residual.
  The relative residual is the last solve's (`mg_last_residual`).
- `summ.py` → `summary.md`; max $|\nabla\cdot U|$ is the largest logged value of the timing runs ($U_b/\delta$).

**Result** (`summary.md`; FFT 28.2 ms per step, 2.74 ms per solve):

| shape | sweeps per solve | $F$ mean (min–max of 3) | ms / step | relative residual | max $\lvert\nabla\cdot U\rvert$ |
|---|---|---|---|---|---|
| **V(2,1) × 2 (operating point)** | 6 | **1.308** (1.294–1.322) | 30.45 | **5.8e-3** | 1.4e-4 |
| V(1,2) × 2 | 6 | 1.316 (1.304–1.324) | 30.60 | 5.4e-3 | 1.5e-4 |
| V(1,1) × 2 | 4 | 1.139 (1.138–1.140) | 28.93 | 2.1e-2 | 6.0e-4 |
| W(1,1) × 1 | 2 per visit | 1.226 (1.210–1.235) | 29.51 | 7.7e-2 | 3.2e-3 |
| W(2,1) × 1 | 3 per visit | 1.405 (1.382–1.422) | 31.14 | 4.1e-2 | 1.4e-3 |
| V(2,1) × 1 (context) | 3 | 0.799 (0.792–0.807) | 25.99 | 4.4e-2 | 1.5e-3 |

- **No shape meets the adoption rule** (residual at most V(2,1)×2's and $F$ lower beyond the repeat spread):
  - V(1,2)×2 reaches the same residual (5.4e-3 against 5.8e-3, one solve each) at the same $F$ (1.316 against 1.308, within the
    spread). Same sweeps, same cost.
  - V(1,1)×2 is 13 % cheaper, but its residual is 3.6× larger and its divergence 4.4× larger, halfway to the one cycle that shifts
    the statistics (`a012-spread-m60x76x90`). Using it would need its own shift test and would give up accuracy margin.
  - W-cycles add little: W(2,1)×1 reduces the residual only from 4.4e-2 to 4.1e-2 against V(2,1)×1, at 1.76× the cost. The coarse-grid
    correction is already good; the error left after a cycle is the fine-level smoothing's.
- The solve's cost is mostly the smoothing sweeps: V(1,1)×2 does two sweeps per solve fewer than V(2,1)×2 (one per cycle, on every
  level) and costs 0.17 $F$ less, about 0.085 $F$ per sweep.
- **A-017: rejected.** The operating point stays V(2,1)×2. The levers left are a cheaper sweep (A-016, FP32: fewer bytes per sweep) and
  fewer passes over memory (fused residual + restriction).

**Caveats:** one machine, np 5, 280 measured steps per run, 3 repeats. The residual is one solve per shape, so differences below about
10 % (V(1,2) vs V(2,1)) are not resolved.
