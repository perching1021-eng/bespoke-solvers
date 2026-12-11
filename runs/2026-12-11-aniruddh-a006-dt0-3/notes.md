## Question
A-006: is channel395 still as accurate at a larger time step? ADR-0005 counts $\Delta t$ fairly, so if it is, the larger step is a direct
saving in cost per eddy turnover. This run uses $\Delta t = 0.3$.

## Setup
- Binary `74d1d97ff6` (main, clean; built in results/build-main). Mesh 40 x 50 x 30, WALE, 2 ranks (1 x 2 x 1), `--bind-to none`.
- Initial field: the developed field at $t = 4000$ (results/a001/new/restart.bin), the same start as the $\Delta t = 0.2$ reference
  `runs/2026-12-11-aniruddh-o006-halves-new-scheme`.
- 8333 steps ($t = 4000$–6500). The first 1667 steps (500 time units) are discarded. Statistics every 7 steps over
  $t = 4500$–6500 (~2000 time units, ~15.5 eddy turnovers), with halves.
- Logged CFL ($\Delta t \max\sum_i|u_i|/\Delta x_i$, every 250 steps): min/max 0.869 1.233 . The RK3 imaginary-axis limit is $\sqrt3 \approx 1.73$.
- Accuracy only. The machine was busy (OpenFOAM runs in parallel), so the ms/step are not measurements.

## Result (with the reference; criterion $|\varepsilon_q(\Delta t)-\varepsilon_q(0.2)| \le 2\sqrt{\sigma_q^2+\sigma_{q,\mathrm{ref}}^2}$)
| $\Delta t$ | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (h1, h2) | verdict |
|---|---|---|---|---|---|---|---|
| 0.2 (ref) | 0.0273±0.0011 | 0.0766±0.0082 | 0.1522±0.0029 | 0.2010±0.0098 | 0.0208±0.0060 | 390.6 (391.0, 390.2) | |
| 0.3 | 0.0289±0.0016 | 0.0728±0.0065 | 0.1519±0.0061 | 0.2107±0.0090 | 0.0232±0.0078 | 390.7 (390.4, 390.9) | within $2\sigma$ |
| 0.4 | 0.0172±0.0007 | 0.0789±0.0122 | 0.1616±0.0120 | 0.2032±0.0074 | 0.0252±0.0021 | 386.5 (386.0, 387.1) | outside: $U^+$ |
| 0.5 | 0.0108±0.0020 | 0.0847±0.0141 | 0.1754±0.0064 | 0.2051±0.0135 | 0.0272±0.0049 | 383.4 (383.0, 383.9) | outside: $U^+$, $v'^+$ |

This run: $\mathrm{Re}_\tau$ = 390.671583 (driving force). Full errors in `errors.json`.

## Conclusion
- Up to $\Delta t = 0.3$ (max CFL 1.23) the time step leaves the statistics unchanged within the half-window spread.
- From $\Delta t = 0.4$ (max CFL 1.65) $\mathrm{Re}_\tau$ drops by 1–2 %, beyond the spread. $\varepsilon_{U^+}$ shifts (towards the
  DNS, through the lower $u_\tau$), and at 0.5 $v'^+$ degrades.
- All runs stayed stable, even with a CFL up to 1.86.
- $\Delta t = 0.3$ takes 1.5x fewer steps per eddy turnover at the same accuracy. Time per step is independent of $\Delta t$, so that is
  a factor of 1.5 in cost for this code. It is not a speedup claim against OpenFOAM: that needs the scorecard.
- Caveat: one realisation per $\Delta t$, and $\sigma$ from one pair of halves.
