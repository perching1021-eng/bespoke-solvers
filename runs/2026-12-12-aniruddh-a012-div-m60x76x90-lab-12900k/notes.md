# Run: a012-div-m60x76x90-lab-12900k (A-012: end-of-step divergence series with `mg` tol 1e-1 vs `fft`, and the inviscid energy error of the inexact projection)

**Question:** orch's #60 review made $F$, matched accuracy and v3 provisional until item (b) was shown. At `mg_tol` 1e-1 each solve
leaves about 10 % of the stage divergence. Is the end-of-step $\max|\nabla\cdot U|$ and rms bounded over the full scorecard window, with no
drift? Non-blocking: how much energy error does the inexact projection add in A-001's inviscid test?

**Setup:**
- d1 (`aniruddh-lab-12900k`), queue job 310-X (`job.sh`, `job.log`), 2026-12-12 18:48–19:06 UTC.
- Build cc12fde, branch `aniruddh/A-012-div-rms`: main 884e9a5 (with #60 merged) plus two commits.
  - a1b4d63: `Channel::divNorms` adds the volume-weighted rms of $\nabla\cdot U$ to the log line, next to the max. It is computed at the
    end of the step, after the last projection.
  - cc12fde: `test_m3 inviscid <grid> <dims> <mg_tol>`, a measurement mode.
- Built with warnings as errors; ctest 12/12 passed (`ctest.log`).
- Two runs together from the `o009` s1 restart (md5 `in.md5`). Settings: 60x76x90, `time.cfl 1`, `all`, and the window of
  `o009-ours-60x76x90-v1` (18923 steps, `stats.start` 1183, every 12). The log line comes every 50 steps, 379 points per run.
  - `mg-tol1e-1`: np 5, 1x1x5, P-cores 0–4. Same settings as `a012-acc2`'s `mg2-tol1e-1`.
  - `fft`: np 3, `run.dims` auto (1x3x1), P-cores 5–7.

  Two jobs shared the machine, so the step times are not benchmarks.
- `div_series.py` (in this record) writes `series.csv` (step, time, $\max$ and rms of $|\nabla\cdot U|\,\delta/U_b$, with $\delta = 1$ and
  $U_b$ the logged bulk velocity) and `div_summary.md`. `eval.py` writes `eval.md`, the same A/B against v1 plus ADR-0003 as in `a012-acc2`.

**Result 1: divergence** (`div_summary.md`, `series.csv`; non-dimensional, $\times\,\delta/U_b$):

| run | $\max|\nabla\cdot U|$: largest / median over the 379 points | rms: mean of 1st half / 2nd half | rms: mean of each eighth of the window | rms trend over the window (least squares) |
|---|---|---|---|---|
| `mg-tol1e-1` | 1.10e-2 / 6.35e-3 | 2.90e-4 / 2.89e-4 | 2.77, 2.81, 2.99, 3.01, 2.92, 2.89, 2.90, 2.83 (e-4) | +2.1 % ± 3.0 % (1σ, independent points) |
| `fft` | 6.6e-15 / 4.6e-15 | 1.17e-15 / 1.17e-15 | – | −0.2 % |

- **Bounded, no drift.** The rms has the same mean in both halves (2.90e-4, 2.89e-4). The means of the eight blocks scatter by 2.9 % with
  no trend, the first and last are 2.77e-4 and 2.83e-4, and the fitted trend is smaller than its own uncertainty. The block means of the
  max lie between 6.2e-3 and 6.8e-3.
- **The leftover does not accumulate.** The lag-1 autocorrelation of the rms series, at 50 steps, is −0.01. Each step's divergence is new
  and is not carried over, as the incremental-projection argument says: the next projection removes what the last one left. Per point,
  the rms varies 1.4e-4 to 4.3e-4 (17 % std/mean), following the turbulence.
- With `fft` the divergence is round-off, $\sim 10^{-15}$.
- **Logging has no side effects.** `mg-tol1e-1` ends at $t$ = 5310.710682762875 at step 30923, bitwise the same as `a012-acc2`'s
  `mg2-tol1e-1`, which used the same settings and logged every 500 steps. The accuracy below is therefore that run's again: 1.00 cycle per
  solve, last residual 4.7e-2.

**Result 2: accuracy** (`eval.md`; A/B within $2\sigma_\text{comb}$ of v1, and the ADR-0003 gate against scorecard v2's bar):

| run | $\varepsilon_{U^+}$ | $\varepsilon_{u'^+}$ | $\varepsilon_{v'^+}$ | $\varepsilon_{w'^+}$ | $\varepsilon_{uv^+}$ | $\mathrm{Re}_\tau$ | A/B vs v1 | ADR-0003 |
|---|---|---|---|---|---|---|---|---|
| v1 (`o009-ours-60x76x90-v1`, fft, np 4) | 0.0498 ± 0.0021 | 0.0905 ± 0.0094 | 0.0427 ± 0.0025 | 0.0578 ± 0.0080 | 0.0150 ± 0.0059 | 399.7 | – | pass |
| `fft` (this job, np 3) | 0.0497 ± 0.0009 | 0.0902 ± 0.0074 | 0.0480 ± 0.0049 | 0.0614 ± 0.0073 | 0.0155 ± 0.0021 | 399.8 | yes | pass |
| `mg-tol1e-1` (np 5) | 0.0461 ± 0.0015 | 0.0826 ± 0.0047 | 0.0369 ± 0.0033 | 0.0603 ± 0.0085 | 0.0140 ± 0.0078 | 398.3 | yes | pass |

- `mg-tol1e-1` against this job's `fft` (the same build): $U^+$ −0.0036 against $2\sigma_\text{comb}$ = 0.0035, so just outside. $v'^+$ −0.0111
  against 0.0118, inside. The other three are inside.
- Across the five distinct full-window `mg` runs (`a012-acc` and `a012-acc2`; this job's run repeats `a012-acc2`'s bitwise),
  $\varepsilon_{U^+}$ is 0.0461–0.0505, mean 0.0478. Both
  `fft` runs give 0.0497–0.0498.
- Whether `mg` shifts $\varepsilon_{U^+}$ by about −0.002 to −0.004, or this is run-to-run spread, is open. The `fft` spread has two
  samples. Spread runs at np 6 and np 2 for both solvers are queued (d1 job 311, lab-2 job 302).
- Either way the shift is about 3 % of the $U^+$ bar (0.115).

**Result 3: inviscid energy test with `mg`** (`inviscid/`; `test_m3 inviscid`, 16³, $\Delta t$ 0.004 → 0.002 to $t$ 0.4; np 1 and np 4 on
1x1x4 give the same numbers):

| grid | exact projection (`a001-energy-ctest-lab-12900k`) | `mg` tol 1e-1 | `mg` tol 1e-2 |
|---|---|---|---|
| uniform | −2.11e-7 → −2.64e-8 (ratio 8.00) | −2.39e-7 → −3.32e-8 (7.20) | −2.13e-7 → −2.69e-8 (7.93) |
| graded 10.7 | −2.32e-7 → −2.90e-8 (7.99) | −2.61e-7 → −3.60e-8 (7.24) | −2.33e-7 → −2.93e-8 (7.94) |

- **At tol 1e-1 the inexact projection adds a dissipative energy error.** It is −2.9e-8 at $\Delta t$ and −7.0e-9 at $\Delta t/2$,
  12–13 % and 24–26 % of RK3's own error. It shrinks about 4× per halving, i.e. as $\Delta t^2$, one order below RK3's $\Delta t^3$.
- At tol 1e-2 the added error is at most 2 % of RK3's.
- $x$-momentum is conserved to round-off in all runs, because the projection's correction is a discrete gradient.
- These are relative energy changes of order $10^{-7}$ over 0.4 time units at CFL 0.04–0.13.

**Conclusion:**
- Item (b) passes. With `mg` at tol 1e-1 the end-of-step divergence is bounded and steady over the full window: rms 2.9e-4 and max ≤ 1.1e-2
  in $\delta/U_b$ units, with no drift. It does not accumulate from step to step.
- Item (a) is `a012-acc2`, run on the identical solver tree; it passes too.
- The inexact projection's energy error is small and dissipative, and scales as $\Delta t^2$.
- Open, and not part of (a) or (b): a possible small $\varepsilon_{U^+}$ shift of `mg` against `fft`. Jobs 311 and 302 will measure the
  spread.
