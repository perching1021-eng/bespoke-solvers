# Run: a012-acc2-m60x76x90-lab-12900k (A-012: final-build confirmation, the full ctest and full-window accuracy of the multigrid solve)

**Question:** does the final PoissonMG (c8fda9c, PR #60's code) pass the full ctest? Is it accurate at its operating point on the
full scorecard window, in the same sense as the older build (record `a012-acc-m60x76x90-lab-12900k`)? The operating point is
`mg_tol` 1e-1, which is one V(2,1) cycle per solve, and fixed 1 cycle.

**Setup:**
- d1 (`aniruddh-lab-12900k`), queue job 291-X: build c8fda9c from `results/a012.bundle`, then `ctest --test-dir` (`ctest.log`).
- Then two runs together from the `o009` s1 restart (md5 in `in.md5`), on 60x76x90 with `time.cfl 1`, `all`, guess zero, over the window
  of `o009-ours-60x76x90-v1` (18923 steps, `stats.start` 1183, every 12; 1478 samples, about 24.5 eddy turnovers):

  | run | setting | ranks | P-cores |
  |---|---|---|---|
  | `mg2-tol1e-1` | `mg_tol` 1e-1 | 5 | 0–4 |
  | `mg2-fix1` | `mg_tol 0`, `mg_max_cycles 1` | 3 | 5–7 |

  One rank per core (`bindings.txt`). Accuracy only: two jobs shared the machine, so the step times are not benchmarks.
- `eval.py` (in this record) runs `compare.py --halves` and compares with v1 ($2\sigma_\text{comb}$) and the scorecard-v2 bar.

**Result:**
- **ctest: 12/12 passed** (`solver_m2` includes m2-mg-1/2/3/6 and m2-mg90-1/5).
- **Accuracy** (`eval.md`):

| run | V-cycles per solve | $\varepsilon_{U^+}$ (v1 0.0498 ± 0.0021) | largest change / $2\sigma_\text{comb}$ | $\mathrm{Re}_\tau$ (v1 399.7) | A/B on all 5 | ADR-0003 |
|---|---|---|---|---|---|---|
| `mg2-tol1e-1` | **1.00** (every solve met 1e-1 in one cycle; last residual 4.7e-2) | 0.0461 ± 0.0015 | $v'^+$ −0.0057 / 0.0082 | 398.3 | **yes** | pass |
| `mg2-fix1` | 1 | 0.0464 ± 0.0006 | $U^+$ −0.0034 / 0.0044 | 398.4 | **yes** | pass |

- No capped solves, no all-to-alls.

**Conclusion:** PR #60's code passes the tests, and at one V(2,1) cycle per solve it reproduces the FFT run's statistics within
$2\sigma_\text{comb}$ on all five quantities. ADR-0003 passes. This confirms the operating point used for $F$ (record
`a012-mg-round3-m60x76x90-lab-12900k-2`) and the projection (`o017-layout-projection-v3`).

**End-of-step divergence** (added 2026-12-12 at orch's request, #60 review item (b); from the `max|div|` column of the two logs, 38 lines
each, every 500 steps from step 12500 to 30923; non-dimensional $\times\,\delta/U_b$ with $U_b$ = 0.1335):

| run | median, first quarter | median, last quarter | largest | raw (first / last quarter median, largest) |
|---|---|---|---|---|
| `mg2-tol1e-1` | 6.4e-3 | 5.8e-3 | 9.4e-3 | 8.53e-4 / 7.71e-4 / 1.26e-3 |
| `mg2-fix1` | 6.4e-3 | 6.6e-3 | 9.0e-3 | 8.49e-4 / 8.86e-4 / 1.20e-3 |

Bounded, with no drift between the first and last quarter. The FFT is at round-off. The same series every 50 steps, with the rms
(2.9e-4 $U_b/\delta$ in both halves), is in `a012-div-m60x76x90-lab-12900k`; its `mg` run ends bitwise equal to `mg2-tol1e-1` here.
