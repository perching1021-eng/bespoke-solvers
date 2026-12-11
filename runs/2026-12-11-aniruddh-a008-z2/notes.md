## Question
A-008: does doubling the spanwise resolution fix our $w'^+$ error? On the stock mesh $\varepsilon_{w'^+}$ is 0.21 against pimpleFoam's
0.148, which would fail the ADR-0007 gate.

## Setup
- Binary `74d1d97ff6` (main, clean; results/build-main).
- Mesh **40 x 50 x 60** (`make_grid.py --nz 60`): the same box and $y$ grading, $\Delta z^+ \approx 13$ instead of 26. 120k cells.
- WALE, $\Delta t = 0.3$, 2 ranks (1 x 2 x 1), `--bind-to none`. Started from laminar + noise (0.3).
- 13333 steps ($t = 0$–4000). Statistics from step 5000 ($t = 1500$), every 7 steps, 1190 samples. Halves 1500–2750 and 2750–4000.
- The $u_\tau$ in the log has been steady since $t \approx 400$.
- CFL during the statistics: 0.93–1.51. That is **above** the ~1.2 edge where A-006 saw no time-step effect on the stock mesh. On the
  stock mesh a larger CFL *lowered* $\mathrm{Re}_\tau$.
- Accuracy only. The machine was busy.

## Result
| | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (h1, h2) |
|---|---|---|---|---|---|---|
| stock mesh, $\Delta t$ 0.3 (`a006-dt0-3`) | 0.0289±0.0016 | 0.0728±0.0065 | 0.1519±0.0061 | 0.2107±0.0090 | 0.0232±0.0078 | 390.7 (390.4, 390.9) |
| **40 x 50 x 60** | 0.0574±0.0012 | 0.0700±0.0074 | 0.0631±0.0053 | 0.0668±0.0087 | 0.0193±0.0077 | 402.5 (403.0, 402.0) |

For comparison, pimpleFoam on the stock mesh, provisional from the first steady half (O-007): 0.106, 0.176, 0.197, 0.148, 0.072;
$\mathrm{Re}_\tau$ 344.8.

## Conclusion
- Doubling $N_z$ cuts the $w'^+$ and $v'^+$ errors by about 3x. $\mathrm{Re}_\tau$ overshoots by 2.6 %, so $\varepsilon_{U^+}$ doubles,
  but it is still well inside pimpleFoam's error.
- Every quantity would pass the ADR-0007 margin against the provisional pimpleFoam bar, at 2x the cells.
- Caveats: one realisation; the max CFL above 1.2 (a CFL-adaptive $\Delta t$, A-007, would control this); the bar is provisional
  until T-004.
