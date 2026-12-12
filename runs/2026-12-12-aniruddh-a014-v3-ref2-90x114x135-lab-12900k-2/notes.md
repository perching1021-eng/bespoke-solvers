# Run: a014-v3-ref2-90x114x135-lab-12900k-2 (scorecard v3 refinement: multigrid at 2 fixed V(2,1) cycles per solve, 90x114x135)

**Question:** Does the refined mesh 90x114x135 (B.3b partner of the 60x76x90 scorecard mesh) pass with the multigrid at the amended operating point?

**Setup:**
- `aniruddh-lab-12900k-2`, queue job 319 (`job-319.sh`, `job-319.log`), build 9ac6742, `-Werror`.
- np 5 (1x1x5) on P-cores 0–4, alongside the accuracy run (`a014-v3-acc-60x76x90-lab-12900k-2`). Untimed.
- Stage 2 from v2's stage-1 restart (`results/o014ref2/s1/restart.bin`, grid `o014ref2/grid-90x114x135.dat`, `in.md5`), with v2's stage-2
  steps, start and interval: 27 396 / 1713 / 17. `time.cfl 1.0`.
- Same poisson keys as the accuracy run. `compare.py` against MKM 395 (`compare.txt`, `errors.json`).

**Result:**

| q | ε v3 (mg) | σ (halves) | ε v2 (FFT, `o014-ours-90x114x135`) | σ v2 | $\lvert\Delta\rvert/\sigma_\text{comb}$ |
|---|---|---|---|---|---|
| $U^+$ | 0.0178 | 0.0010 | 0.0213 | 0.0009 | 2.65 |
| $u'^+$ | 0.0706 | 0.0102 | 0.0851 | 0.0056 | 1.25 |
| $v'^+$ | 0.0314 | 0.0028 | 0.0296 | 0.0044 | 0.34 |
| $w'^+$ | 0.0432 | 0.0034 | 0.0437 | 0.0047 | 0.10 |
| $-\overline{u'v'}^+$ | 0.0117 | 0.0041 | 0.0107 | 0.0051 | 0.16 |

- $\mathrm{Re}_\tau$ 387.1 (v2 388.5); window 23.5 eddy turnovers.
- 2.00 cycles per solve over 82 188 solves, 0 capped. Mean $\Delta t$ 0.118385.
- $\max\lvert\nabla\cdot U\rvert$ median $1.7\times10^{-4}$ raw ($1.3\times10^{-3}\,U_b/\delta$).
- `bench/score.py` (dry run): refinement gate B.3b with the v3 accuracy run as the base: factor 1.5 PASS; config diff (only `run.*`, grid and
  steps) PASS; part (a) PASS on every quantity, and every error falls: $U^+$ 0.0512 → 0.0178, $u'^+$ 0.0964 → 0.0706, $v'^+$ 0.0413 → 0.0314,
  $w'^+$ 0.0576 → 0.0432, $-\overline{u'v'}^+$ 0.0166 → 0.0117; part (b) PASS.

**Note:**
- $U^+$ differs from v2 by $2.65\,\sigma_\text{comb}$, toward the DNS. The halves-σ of $U^+$ underestimates the run-to-run spread: pimpleFoam's two
  chaotically different runs of one mesh differ by $2.1\,\sigma_\text{comb}$ in $U^+$ (`a011-of-60x76x90-np6`). So this is not evidence of a solver
  difference.
- At the scorecard mesh the same comparison is within $0.62\,\sigma$ (`a014-v3-acc-60x76x90-lab-12900k-2`).
