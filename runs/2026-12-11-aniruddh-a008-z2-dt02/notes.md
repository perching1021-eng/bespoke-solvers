## Question
A-008 caveat check: on 40 x 50 x 60, the $\Delta t = 0.3$ run reached a max CFL of 1.5, above the ~1.2 edge that A-006 found on the stock
mesh. Do its statistics change at $\Delta t = 0.2$?

## Setup
- Binary `74d1d97ff6` (main). Mesh 40 x 50 x 60, WALE, 2 ranks, `--bind-to none`.
- Started from the end of run `a008-z2` ($t = 4000$). 12500 steps at $\Delta t = 0.2$; the first 2500 (500 time units) are discarded.
- Statistics every 10 steps over $t = 4500$–6500 (1000 samples), with halves.
- Max CFL during the statistics: 0.97. Accuracy only; the machine was busy.

## Result
| | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (h1, h2) |
|---|---|---|---|---|---|---|
| $\Delta t$ 0.3 (`a008-z2`) | 0.0574±0.0012 | 0.0700±0.0074 | 0.0631±0.0053 | 0.0668±0.0087 | 0.0193±0.0077 | 402.5 (403.0, 402.0) |
| **$\Delta t$ 0.2** | 0.0647±0.0009 | 0.0633±0.0090 | 0.0600±0.0035 | 0.0684±0.0104 | 0.0207±0.0047 | 405.4 (405.6, 405.2) |

## Conclusion
- At max CFL 1.5, $\mathrm{Re}_\tau$ is 0.7 % lower than at max CFL ~1. This is the same direction as on the stock mesh (A-006).
- With the time step converged, the 2x-spanwise mesh gives $\mathrm{Re}_\tau$ ≈ 405 (+3.4 % vs the DNS) and $\varepsilon_{U^+}$ = 0.065. The
  fluctuations are unchanged within $2\sigma$, and everything is still well inside pimpleFoam's provisional bar.
- A fixed $\Delta t$ does not transfer between meshes (0.3 is fine on the stock mesh but not here). That supports a CFL-controlled step
  (A-007, target max CFL ≈ 1.2).
