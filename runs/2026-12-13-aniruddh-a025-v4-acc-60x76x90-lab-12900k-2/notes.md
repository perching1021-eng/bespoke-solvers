# Run: a025-v4-acc-60x76x90-lab-12900k-2 (scorecard v4 accuracy: multigrid, 2 fixed V(2,1) cycles, mixed precision, vectorised rhs)

**Question:** Does the scorecard mesh (60x76x90) still pass the accuracy gate, and match v3's run, at the configuration we ship: mixed
precision (ADR-0009 amendment 2) and A-005's vectorised `rhs`?

**Setup:**
- `aniruddh-lab-12900k-2`, queue job 341 (`341-X-a025-gates-m2.sh`, `job-341.log`). Build: candidate a43b709 (`commit.txt`), `-Werror`,
  ctest 12/12. Its `solvers/` tree (b252320) is identical to main 665ced3's.
- np 3 (1x1x3) on P-cores 5–7, alongside the refinement run (`a025-v4-ref2-90x114x135-lab-12900k-2`) on cores 0–4. Untimed.
- The same restart, window and sampling as v3: from the o009 stage-1 restart (`in.md5`) over o009-v1's window, 18 923 steps, statistics
  from step 1183, every 12, `time.cfl 1.0`.
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, **`mg_precision=mixed`**, `run.dims=1,3`.
- `compare.py` against MKM 395, with OF = `o007-of-consistent` (`compare.txt`, `errors.json`).

**Result:**

| q | ε v4 | σ (halves) | ε v3 (`a014-v3-acc-60x76x90-lab-12900k-2`) | σ v3 | $\lvert\Delta\rvert/\sigma_\text{comb}$ | ε OF stock |
|---|---|---|---|---|---|---|
| $U^+$ | 0.0479 | 0.0018 | 0.0512 | 0.0010 | 1.68 | 0.1050 |
| $u'^+$ | 0.0842 | 0.0064 | 0.0964 | 0.0055 | 1.45 | 0.1788 |
| $v'^+$ | 0.0436 | 0.0026 | 0.0413 | 0.0039 | 0.49 | 0.1861 |
| $w'^+$ | 0.0587 | 0.0063 | 0.0576 | 0.0044 | 0.14 | 0.1347 |
| $-\overline{u'v'}^+$ | 0.0151 | 0.0054 | 0.0166 | 0.0044 | 0.20 | 0.0723 |

- $\mathrm{Re}_\tau$ 399.0 (v3 400.4, v2 399.7); the window is 24.8 eddy turnovers.
- 2 cycles in each of the 56 769 solves. Mean $\Delta t$ **0.174837** (v3 0.172113); this is `dt.ours` for the card.
- End-of-step $\max\lvert\nabla\cdot U\rvert$ (the log column, raw): median 8.5e-5, largest 1.65e-4, i.e. $6.4\times10^{-4}$ and
  $1.2\times10^{-3}\,U_b/\delta$ ($U_b$ 0.1335). The rms median is $4.0\times10^{-5}\,U_b/\delta$. All as in v3 and ADR-0009.
- Every quantity is within $2\sigma_\text{comb}$ of v3. The largest differences ($U^+$ 1.68, $u'^+$ 1.45) move toward the DNS. This
  is a different trajectory, from a different build and precision; the A-024 spread test showed run-to-run differences of this size.

**Conclusion:** scorecard v4's accuracy input. The gate verdict is `bench/score.py`'s (`scorecard-v4-a025`).
