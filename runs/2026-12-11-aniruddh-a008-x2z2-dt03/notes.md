## Question
A-008: does refining $x$ as well as $z$ (80 x 50 x 60, 4x the cells) improve on 40 x 50 x 60?

## Setup
- Binary `74d1d97ff6` (main). Mesh **80 x 50 x 60** (`make_grid.py --nx 80 --nz 60`), $\Delta x^+ \approx 20$, $\Delta z^+ \approx 13$; 240k
  cells.
- WALE, **$\Delta t = 0.3$**, 2 ranks. Started from laminar + noise. 13333 steps ($t = 0$–4000), statistics from $t = 1500$ every 7 steps.
- **Max CFL during the statistics: 1.33–2.08.** That is far above the ~1.2 edge. On the stock mesh a max CFL of 1.86 lowered
  $\mathrm{Re}_\tau$ by 2 % (A-006).
- Accuracy only; the machine was busy.

## Result
| | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (h1, h2) |
|---|---|---|---|---|---|---|
| 40 x 50 x 60, $\Delta t$ 0.2 (`a008-z2-dt02`) | 0.0647±0.0009 | 0.0633±0.0090 | 0.0600±0.0035 | 0.0684±0.0104 | 0.0207±0.0047 | 405.4 (405.6, 405.2) |
| **80 x 50 x 60, $\Delta t$ 0.3** | 0.0133±0.0016 | 0.0236±0.0112 | 0.0956±0.0087 | 0.0864±0.0116 | 0.0211±0.0098 | 385.0 (386.5, 383.5) |

## Conclusion
**Not time-step converged; do not use it as the 80 x 50 x 60 result.**
- The low $\mathrm{Re}_\tau$ and the small $\varepsilon_{U^+}$ are at least partly the time-step effect.
- A rerun at $\Delta t = 0.17$ (expected max CFL ≈ 1.2) from this run's end state follows as `a008-x2z2-dt017`.
- Kept as evidence that a fixed $\Delta t$ goes wrong as the mesh is refined (A-007).
