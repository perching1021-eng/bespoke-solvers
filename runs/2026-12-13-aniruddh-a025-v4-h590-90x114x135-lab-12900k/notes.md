# Run: a025-v4-h590-90x114x135-lab-12900k (scorecard v4's Re_tau 590 hold-out: multigrid, 2 fixed V(2,1) cycles, mixed, vectorised rhs)

**What:** scorecard v4 (A-025) ships the multigrid at ADR-0009's operating point, in mixed precision (amendment 2), with A-005's vectorised
`rhs`. This is its hold-out case. It repeats v3's job 321 (`a014-v3-h590-90x114x135-lab-12900k`) with only the build and the precision
changed.

**Setup:**
- Machine `aniruddh-lab-12900k` (d1), queue job 328 (`job-328.sh`, `job-328.log`).
- Build: candidate a43b709 (`commit.txt`), `-Werror`, ctest 12/12 (`ctest.log`). Its `solvers/` tree (b252320) is identical to main 665ced3's.
- Mesh 90x114x135 (`o014h590/grid-590-g60.dat`), from v2's stage-1 restart (`o014h590/s1`, `in.md5`).
- `case.Ubulk` 0.21907, `time.cfl` 1.0, 35 020 steps, statistics from step 3184 every 32 steps. np 5 (1x1x5) on P-cores 0–4. As v3.
- Keys: `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, **`mg_precision=mixed`**.
- Compared with `compare.py --re-target 590` against MKM 590 (`compare.txt`, `errors.json`). σ comes from the window halves.

**Result:**

| q | ε v4 | σ (halves) | ε v3 | σ v3 | $\lvert\Delta\rvert/\sigma_\text{comb}$ | ε v2 (FFT) | bar (absolute 395 bar) |
|---|---|---|---|---|---|---|---|
| $U^+$ | 0.0457 | 0.0015 | 0.0508 | 0.0004 | 3.3 | 0.0484 | 0.1150 |
| $u'^+$ | 0.1105 | 0.0053 | 0.0977 | 0.0016 | 2.3 | 0.1031 | 0.1888 |
| $v'^+$ | 0.0387 | 0.0026 | 0.0357 | 0.0026 | 0.8 | 0.0384 | 0.1961 |
| $w'^+$ | 0.0497 | 0.0050 | 0.0539 | 0.0029 | 0.7 | 0.0531 | 0.1447 |
| $-\overline{u'v'}^+$ | 0.0224 | 0.0032 | 0.0232 | 0.0020 | 0.2 | 0.0231 | 0.0823 |

- $\mathrm{Re}_\tau$ 614.6 (v3 618.2, v2 616.5; DNS 587.2). The window is 24.7 eddy turnovers.
- 2 cycles in each of the 105 060 solves; none capped.
- **Gate:** every quantity is far inside its bar. The largest margin used is $u'^+$: $\varepsilon + k\sigma$ = 0.1211 of 0.1888.
  `bench/score.py` gives holdout **PASS** (`scorecard-v4-a025`).
- **Divergence** at the end of each logged step, over 71 log lines (log column, raw): median $\max\lvert\nabla\cdot U\rvert$ 2.5e-4, largest 3.9e-4.
  Divided by this case's $U_b$ (0.21907), as in v3's record, that is $1.1\times10^{-3}$ and $1.8\times10^{-3}\,U_b/\delta$, with rms median
  $4.5\times10^{-5}$. v3: 1.2e-3, 2.2e-3 and 4.4e-5. The precision changes nothing here.
- **Speed (informational, not scorecard timing):** 84.9 ms/step (max over ranks), against v3's 117.7 on the same machine, mesh and
  ranks. 181 halo exchanges and no all-to-alls per step.

**Caveats:**
- $U^+$ differs from v3 by $3.3\,\sigma_\text{comb}$, toward the DNS, and $u'^+$ by 2.3, away from it.
- v2 lies between v3 and v4 on both quantities. v3 vs v2 differed by 4.4 in $U^+$.
- The halves σ understates the run-to-run spread. Two chaotically different pimpleFoam runs on one mesh differ by $2.1\,\sigma_\text{comb}$
  in $U^+$ (`a011-of-60x76x90-np6`), and the A-024 spread test saw differences of this size between mixed and FFT runs.
- These are three trajectories (v2, v3, v4) from different builds. The spread among them ($U^+$ 0.046–0.051, $u'^+$ 0.098–0.111) is a
  tenth of the bar or less, so it is not evidence of a solver difference.
- One run on one machine. Package at 90–97 °C under thermald (`clocks/clocks.txt`).
