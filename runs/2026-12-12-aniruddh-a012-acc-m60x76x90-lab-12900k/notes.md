# Run: a012-acc-m60x76x90-lab-12900k (A-012: accuracy of the multigrid pressure solve at loose tolerances, full scorecard window)

**Question:** how loosely may the multigrid Poisson solve (`poisson.solver=mg`) be converged before the flow statistics move? Is each
setting within $2\sigma_\text{comb}$ of the FFT run `o009-ours-60x76x90-v1` on all five quantities, and does it pass ADR-0003?

**Setup:**
- Same restart (`o009` s1, md5 in `in.md5`), mesh 60x76x90, `time.cfl 1`, `time.pressure_stages=all`, and the same averaging plan as
  `o009-ours-60x76x90-v1`: 18923 steps, `stats.start` 1183, every 12. That gives 1478 samples over 24.5 eddy turnovers
  ($t$ 2248.9–5323.3).
- `poisson.solver=mg`, `poisson.mg_guess=zero`, three settings run together on `aniruddh-lab-12900k` (d1), queue job 290-X:

  | run | setting | ranks | cores |
  |---|---|---|---|
  | `mg-tol1e-1` | `mg_tol` 1e-1 | 3 | P-cores 0, 2, 4 |
  | `mg-tol1e-2` | `mg_tol` 1e-2 | 3 | cores 6, 8, 10 |
  | `mg-fix1` | fixed 1 cycle per solve (`mg_tol 0`, `mg_max_cycles 1`) | 2 | E-cores 12, 14 |

  `bindings.txt` has the bindings. Accuracy only: the step times are not comparable.
- **Build dd1cf9d** (branch `aniruddh/A-012-mg-prototype`). This is the round-2 algorithm: V(1,1), coarsening by the smallest prime factor (up to
  7), and the coarsest grid (1x76x3 here) gathered and solved exactly. Its cycle is **weaker** than the final c8fda9c (V(2,1), factor 2 or 3).
- Evaluated with `eval.py` (in this record; a copy of `results/o016/eval.py` writing `results/a012/eval.md`). It runs
  `cases/channel395/validate/compare.py --halves` and compares with v1 and with the scorecard-v2 bar.

**Result** (`eval.md`; ε ± σ from the halves):

| run | V-cycles per solve | last residual | $\varepsilon_{U^+}$ (v1 0.0498 ± 0.0021) | $\mathrm{Re}_\tau$ (v1 399.7) | A/B within $2\sigma_\text{comb}$ on all 5 | ADR-0003 |
|---|---|---|---|---|---|---|
| `mg-tol1e-1` | 1.73 | 2.5e-2 | 0.0483 ± 0.0012 | 399.2 | **yes** | pass |
| `mg-tol1e-2` | 3.00 | 5.6e-3 | 0.0478 ± 0.0007 | 399.1 | **yes** | pass |
| `mg-fix1` | 1 | (not checked) | 0.0505 ± 0.0009 | 400.1 | **yes** | pass |

- Largest change against v1 on any quantity: $-0.0052$ ($u'^+$, tol 1e-1, against $2\sigma_\text{comb}$ 0.0367).
- **Even one weak V(1,1) cycle per solve, with no convergence check, leaves the statistics unchanged** within the noise. The
  projection is incremental, and the next projection removes the divergence that an inexact solve leaves.
- No capped solves.

**Conclusion:** at `mg_tol` 1e-1 the multigrid solve is accurate for the scorecard statistics. The final build reaches 1e-1 in one
V(2,1) cycle per solve (record `a012-mg-round3-m60x76x90-lab-12900k-2`), so it is at least as converged per solve as these runs. A
final-build confirmation (c8fda9c: tol 1e-1 at np 5, fixed 1 cycle at np 3, plus the full ctest) is d1 queue job 291-X, record
`a012-acc2-m60x76x90-lab-12900k`.
