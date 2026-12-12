# Run: a014-v3-acc-60x76x90-lab-12900k-2 (scorecard v3 accuracy: multigrid at 2 fixed V(2,1) cycles per solve, 60x76x90)

**Question:** Does the scorecard mesh (60x76x90) still pass the accuracy gate, and match v2's FFT run, when every pressure solve is the multigrid at the
amended operating point (ADR-0009 amendment #75: 2 fixed V(2,1) cycles per solve, `mg_tol 0`, `mg_max_cycles 2`, guess zero)?

**Setup:**
- `aniruddh-lab-12900k-2`, queue job 319 (`job-319.sh`, `job-319.log`), build 9ac6742 (A-015 agglomeration; same multigrid as main), `-Werror`.
- np 3 (1x1x3) on P-cores 5–7, alongside the refinement run (`a014-v3-ref2-90x114x135-lab-12900k-2`) on cores 0–4. Untimed.
- From the o009 stage-1 restart (`results/o016/in/restart.bin`, `in.md5`) over o009-v1's window: 18 923 steps, statistics from step 1183, every 12. `time.cfl 1.0`.
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `run.dims=1,3`.
- `compare.py` against MKM 395, with OF = `o007-of-consistent` (`compare.txt`, `errors.json`).

**Result:**

| q | ε v3 (mg) | σ (halves) | ε v2 (FFT, `o009-ours-60x76x90-v1`) | σ v2 | $\lvert\Delta\rvert/\sigma_\text{comb}$ | ε OF stock |
|---|---|---|---|---|---|---|
| $U^+$ | 0.0512 | 0.0010 | 0.0498 | 0.0021 | 0.62 | 0.1050 |
| $u'^+$ | 0.0964 | 0.0055 | 0.0905 | 0.0094 | 0.54 | 0.1788 |
| $v'^+$ | 0.0413 | 0.0039 | 0.0427 | 0.0025 | 0.30 | 0.1861 |
| $w'^+$ | 0.0576 | 0.0044 | 0.0578 | 0.0080 | 0.02 | 0.1347 |
| $-\overline{u'v'}^+$ | 0.0166 | 0.0044 | 0.0150 | 0.0059 | 0.22 | 0.0723 |

- $\mathrm{Re}_\tau$ 400.4 (v2 399.7); window 24.5 eddy turnovers.
- 2.00 cycles in each of the 56 769 solves, 0 capped. Mean $\Delta t$ 0.172113.
- End-of-step $\max\lvert\nabla\cdot U\rvert$ (raw, `log.txt`): median $8.4\times10^{-5}$, largest $1.6\times10^{-4}$, i.e. $6.3\times10^{-4}$ and $1.2\times10^{-3}$ in $U_b/\delta$ ($U_b$ 0.1335). That is as in `a012-spread-t2-m60x76x90`.
- `bench/score.py` (dry run, `results/eval`): accuracy gate PASS on every quantity.

**Conclusion:** at 2 fixed cycles the multigrid run is indistinguishable from v2's FFT run: every quantity is within $0.62\,\sigma_\text{comb}$. That agrees with
`a012-spread-t2-m60x76x90` (no shift at 2 cycles over 3 + 4 runs). This run is scorecard v3's accuracy input.
