# Run: a012-spread-t2-m60x76x90 (do two V(2,1) cycles per solve shift the statistics against FFT?)

**Question:** one V(2,1) cycle per solve (tol 1e-1) shifts $\varepsilon_{U^+}$, $\varepsilon_{\overline{uv}^+}$ and $\mathrm{Re}_\tau$
toward the DNS against FFT (`a012-spread-m60x76x90`, $n = 4 + 4$, $|t|$ 3.5–4.1). Does two cycles per solve, the amended operating
point, still shift them? Orch's condition for scorecard v3 (2026-12-12 19:58Z): `mg_cycles_per_solve` 2.00 and no shift, with the
same design.

**Setup:**
- `aniruddh-lab-12900k` (d1), queue job 314-X (`job-314-d1.sh`, `job-314.log`), build cc12fde (the build of job 311, the 1-cycle mg
  runs).
- Three full-window runs from the scorecard restart (o009 s1), `poisson.solver=mg`, `poisson.mg_tol` 1e-2, guess zero, V(2,1),
  `time.cfl 1`, `all`, 18923 steps, statistics from step 1183 every 12, log every 50: np 5, 2 and 1 (`run.dims` 1,np). The three ran
  at the same time on the 8 P-cores (one rank per core), so their times per step are not timings.
- tol 1e-2 always stops after cycle 2 (below), so these runs are the arithmetic of 2 fixed cycles (`mg_tol 0`, `mg_max_cycles 2`): the
  fixed count only skips the residual norm, which does not change the iterate.
- The 4 FFT runs and the 4 one-cycle runs are those of `a012-spread-m60x76x90`. `eval.py` per run (`eval.md`, `t2-np*/errors.json`),
  `spread.py` (`spread.md`; reads every input from the registered records), `div_series.py` (`div.md`, `series.csv`).

**Result:**
- **Cycles:** 2.00 per solve and 0 capped in all three runs (3 × 56,769 solves). Relative residual after the last solve 6.2e-3 /
  7.3e-3 / 6.3e-3.
- **No shift.** Two cycles against FFT, Welch's $t$ (mg $n$ = 3, FFT $n$ = 4):

| q | FFT mean ± sd | 2 cycles mean ± sd | 2 cycles − FFT | $t$ | 1 cycle − FFT ($t$) |
|---|---|---|---|---|---|
| $\varepsilon_{U^+}$ | 0.0490 ± 0.0012 | 0.0492 ± 0.0016 | +0.0003 | +0.23 | −0.0027 (−3.53) |
| $\varepsilon_{u_\text{rms}^+}$ | 0.0873 ± 0.0052 | 0.0917 ± 0.0074 | +0.0045 | +0.90 | −0.0034 (−0.90) |
| $\varepsilon_{v_\text{rms}^+}$ | 0.0421 ± 0.0052 | 0.0414 ± 0.0014 | −0.0007 | −0.26 | −0.0033 (−1.13) |
| $\varepsilon_{w_\text{rms}^+}$ | 0.0575 ± 0.0036 | 0.0560 ± 0.0034 | −0.0015 | −0.56 | +0.0008 (+0.33) |
| $\varepsilon_{\overline{uv}^+}$ | 0.0152 ± 0.0005 | 0.0158 ± 0.0004 | +0.0006 | +1.80 | −0.0011 (−4.10) |
| $\mathrm{Re}_\tau$ | 399.5 ± 0.4 | 399.6 ± 0.6 | +0.10 | +0.23 | −1.13 (−4.08) |

  - Every $|t| < 2$. $\mathrm{Re}_\tau$ and $\varepsilon_{U^+}$ match FFT to within 0.1 and 0.0003.
  - $\overline{uv}^+$ is the closest call: +0.0006 ($t$ +1.80, away from the DNS), against −0.0011 ($t$ −4.10) at one cycle. Its sign
    is opposite to the one-cycle shift, so it is not the inexact projection's dissipation; with $n$ = 3 it is not resolved from zero.
- Each run alone: A/B within $2\sigma_\text{comb}$ of the `all` reference on every quantity, and ADR-0003 PASS (`eval.md`;
  $\mathrm{Re}_\tau$ 399.9 / 400.0 / 398.9).
- **Divergence** (`div.md`, $U_b/\delta$ units, 379 samples per run): median end-of-step $\max|\nabla\cdot U|$ 6.5e-4 / 9.3e-4 /
  6.3e-4, largest 1.4e-3 / 1.8e-3 / 1.1e-3, rms 3.9e-5 / 4.4e-5 / 4.0e-5, flat over the window (drift +1 to +4 %).

**Caveats:** $n$ = 3 against 4, one machine for the two-cycle runs (the FFT runs are on the laptop, d1 and lab-2), runs differ only in the rank count
(their trajectories diverge through round-off). A shift smaller than about one sample sd (0.0004 in $\varepsilon_{\overline{uv}^+}$,
0.5 in $\mathrm{Re}_\tau$) would not be resolved.
