# Run: a025-v4-ref2-90x114x135-lab-12900k-2 (scorecard v4 refinement: 90x114x135, multigrid, 2 fixed cycles, mixed precision)

**Question:** The refinement gate (B.3b) at v4's configuration: does 60x76x90 hold against 90x114x135 with the multigrid in mixed
precision and the vectorised `rhs`?

**Setup:**
- `aniruddh-lab-12900k-2`, queue job 341 (`341-X-a025-gates-m2.sh`, `job-341.log`). Build: candidate a43b709 (`commit.txt`, `solvers/`
  tree identical to main 665ced3), `-Werror`, ctest 12/12.
- np 5 (1x1x5) on P-cores 0–4, alongside the accuracy run on cores 5–7. Untimed.
- v2's and v3's stage 2: from the v2 stage-1 restart (`o014ref2/s1`, `in.md5`), 27 396 steps, statistics from step 1713, every 17,
  `time.cfl 1.0`.
- The same poisson keys as the accuracy run, including `mg_precision=mixed` (the spec's config-diff gate). `run.dims=1,5`.
- `compare.py` against MKM 395 (`compare.txt`, `errors.json`).

**Result:**

| q | ε v4 | σ (halves) | ε v3 (`a014-v3-ref2-90x114x135-lab-12900k-2`) | σ v3 | $\lvert\Delta\rvert/\sigma_\text{comb}$ |
|---|---|---|---|---|---|
| $U^+$ | 0.0182 | 0.0003 | 0.0178 | 0.0010 | 0.40 |
| $u'^+$ | 0.0731 | 0.0030 | 0.0706 | 0.0102 | 0.24 |
| $v'^+$ | 0.0293 | 0.0080 | 0.0314 | 0.0028 | 0.25 |
| $w'^+$ | 0.0482 | 0.0112 | 0.0432 | 0.0034 | 0.43 |
| $-\overline{u'v'}^+$ | 0.0112 | 0.0116 | 0.0117 | 0.0041 | 0.05 |

- $\mathrm{Re}_\tau$ 387.4 (v3 387.1); the window is 23.5 eddy turnovers. 2 cycles in each of the 82 188 solves. Mean $\Delta t$ 0.118068.
- End-of-step $\max\lvert\nabla\cdot U\rvert$ (raw): median 1.75e-4, i.e. $1.3\times10^{-3}\,U_b/\delta$, on the finer mesh.
- Every quantity is within $0.5\,\sigma_\text{comb}$ of v3's refined run.

**Conclusion:** scorecard v4's refinement input. B.3b is evaluated by `bench/score.py` (`scorecard-v4-a025`).
