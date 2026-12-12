# Run: a012-spread-m60x76x90 (A-012: is `mg` tol 1e-1's lower $\varepsilon_{U^+}$ a shift, or run-to-run spread?)

**Question (orch 19:13Z, #60 follow-up):** `mg` tol 1e-1 gave $\varepsilon_{U^+}$ 0.0461 and 0.0464 (`a012-acc2`), while `fft` gave
0.0498 (v1) and 0.0497 (job 310). The difference, −0.0036, is about the size of its own $2\sigma$ (0.0035). Is it chaotic spread, or a
real shift? If real, it's the O-016 pattern (an error in the projection that happens to move $U^+$ towards the DNS), and tol 1e-2 is
the fallback operating point.

**Setup:**
- Same restart (md5 `in-*.md5`, the `o009` s1 spin-up), same window and settings as `a012-acc2` and job 310: 60x76x90, `time.cfl 1`,
  `all`, 18923 steps, `stats.start` 1183, every 12.
- Same build on both machines: cc12fde (`commit.txt`), branch `aniruddh/A-012-div-rms`, the code of `a012-div` (main 884e9a5 + the
  rms|div| log column), built with warnings as errors on each machine.
- The samples are independent full-window runs at different rank counts. Each count is a different decomposition, so round-off and
  hence the trajectory differ.
- New runs, two per job, run together on P-cores; the step times are not benchmarks:
  - job 311 on d1 (`job-311-d1.sh`, 19:09–19:29Z): `mg-np6` (1x1x6, cores 0–5) and `mg-np2` (1x1x2, cores 6–7). Settings:
    `mg_tol` 1e-1, guess zero.
  - job 302 on lab-2 (`job-302-m2.sh`, 19:09–19:31Z): `fft-np6` (1x6x1) and `fft-np2` (1x2x1).
- Clocks: `clocks-d1.txt`, `clocks-m2.txt`. No throttling; this doesn't matter for accuracy anyway.
- Earlier samples, each from its own record:

  | solver | sample | record |
  |---|---|---|
  | `fft` | v1, np 4, laptop, build 397a509 | `o009-ours-60x76x90-v1` |
  | `fft` | job 310, np 3, d1 | `a012-div-m60x76x90-lab-12900k` |
  | `mg` | `mg2-tol1e-1`, np 5, d1 | `a012-acc2-m60x76x90-lab-12900k` |
  | `mg` | `mg2-fix1` (fixed 1 cycle, which equals tol 1e-1 here), np 3, d1 | `a012-acc2-m60x76x90-lab-12900k` |

  That gives n = 4 per solver.
- `eval.py` (copy of `results/a012/eval.py`) writes each run's `errors.json` with `compare.py` and the A/B table `eval.md`. `spread.py`
  computes the per-solver mean, sample sd and Welch's $t$ and writes `spread.md`.

**Result (`spread.md`):**

| q | `fft` mean ± sd (n 4) | `mg` tol 1e-1 mean ± sd (n 4) | mg − fft | Welch $t$ |
|---|---|---|---|---|
| $\varepsilon_{U^+}$ | 0.0490 ± 0.0012 | 0.0463 ± 0.0009 | −0.0027 | −3.5 |
| $\varepsilon_{u'^+}$ | 0.0873 ± 0.0052 | 0.0839 ± 0.0054 | −0.0034 | −0.9 |
| $\varepsilon_{v'^+}$ | 0.0421 ± 0.0052 | 0.0389 ± 0.0027 | −0.0033 | −1.1 |
| $\varepsilon_{w'^+}$ | 0.0575 ± 0.0036 | 0.0584 ± 0.0037 | +0.0008 | +0.3 |
| $\varepsilon_{\overline{uv}^+}$ | 0.0152 ± 0.0005 | 0.0140 ± 0.0002 | −0.0011 | −4.1 |
| $\mathrm{Re}_\tau$ | 399.5 ± 0.4 | 398.4 ± 0.4 | −1.1 | −4.1 |

- **The difference is a real shift, not spread.**
  - $\overline{uv}^+$ and $\mathrm{Re}_\tau$ separate completely. All four `mg` runs are below all four `fft` runs ($\varepsilon_{\overline{uv}^+}$:
    `mg` 0.0138–0.0143, `fft` 0.0146–0.0157; $\mathrm{Re}_\tau$: `mg` 397.9–398.8, `fft` 398.9–399.8).
  - For $U^+$ the ranges touch: `fft-np6` 0.0472, `mg-np6` 0.0475.
  - With about 5 degrees of freedom, $|t| \approx 4$ is $p \approx 0.01$. That survives a Bonferroni correction over 6 quantities for
    $\overline{uv}^+$ and $\mathrm{Re}_\tau$; for $U^+$ it is marginal.
- **The shift is small and goes toward the DNS** ($\mathrm{Re}_\tau$ 392.24): the $\mathrm{Re}_\tau$ error falls from 7.3 to 6.2, i.e.
  0.3 % of $\mathrm{Re}_\tau$. That matches the extra dissipation measured in `a012-div` (the inexact projection's energy error adds
  12–26 % to RK3's at tol 1e-1). Every run passes ADR-0003 with a wide margin, e.g. $\varepsilon_{U^+} + 2\sigma \le 0.051$ against a
  bar of 0.115.
- **Caveat:** all 8 runs start from the same restart, and statistics start 1183 steps (about 1.6 turnovers) later. The samples may be
  slightly positively correlated, so the sd across samples may underestimate the true spread and inflate $|t|$. The complete
  separation of $\overline{uv}^+$ and $\mathrm{Re}_\tau$ doesn't depend on the sd.
- **Side finding:** the logs show that, before A-015, the hierarchy depends on the layout. 1x1x6 coarsens to
  `5x76x30 > 5x76x6`; 1x1x2 stops at `5x76x10`. At tol 1e-1 both do one cycle per solve, but they leave different residuals. A-015
  (agglomeration) makes the hierarchy the 1-rank one on every layout.

**Consequence (DECISION, aniruddh, following orch's 19:13Z rule):**
- Scorecard v3 does not use tol 1e-1. Accuracy borrowed from a projection error isn't accuracy; same verdict as O-016.
- The v3 runs at tol 1e-1 were stopped 4 minutes in: 312 h590 on d1 and 304 ref2 on lab-2, both rc 143. The timing jobs 313 and 305
  were parked.
- tol 1e-2 ($F$ 1.40 in `a012-mg-round3-m60x76x90-lab-12900k-2`, below the 1.9 bar) is checked for a shift with the same design: job 314 on d1, np 5/2/1, record to
  follow.
- v3 reruns at tol 1e-2 on the A-015 build. At tol 1e-2 the cycle count, and with it the cost, depends on the convergence factor, which
  A-015 changes.
