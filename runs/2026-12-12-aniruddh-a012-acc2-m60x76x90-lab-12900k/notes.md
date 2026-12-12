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
