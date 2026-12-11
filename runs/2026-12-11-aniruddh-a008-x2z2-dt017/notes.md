## Question
A-008: what does 80 x 50 x 60 (2x in $x$ and $z$) give with a converged time step? The $\Delta t = 0.3$ run reached CFL 2.1
(`a008-x2z2-dt03`).

## Setup
- Binary `74d1d97ff6` (main). Mesh 80 x 50 x 60 (240k cells), WALE, 2 ranks, `--bind-to none`.
- Started from the end of `a008-x2z2-dt03` ($t = 4000$). $\Delta t = 0.17$, 14706 steps. The first 2941 steps (500 time units) are
  discarded.
- Statistics every 12 steps over $t = 4500$–6500 (980 samples), with halves. Max CFL during the statistics: 0.78–1.08.
- Accuracy only; the machine was busy.

## Result
| | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (h1, h2) |
|---|---|---|---|---|---|---|
| 40 x 50 x 60, $\Delta t$ 0.2 (`a008-z2-dt02`) | 0.0647±0.0009 | 0.0633±0.0090 | 0.0600±0.0035 | 0.0684±0.0104 | 0.0207±0.0047 | 405.4 (405.6, 405.2) |
| 80 x 50 x 60, $\Delta t$ 0.3 (CFL 2.1, not converged) | 0.0133±0.0016 | 0.0236±0.0112 | 0.0956±0.0087 | 0.0864±0.0116 | 0.0211±0.0098 | 385.0 (386.5, 383.5) |
| **80 x 50 x 60, $\Delta t$ 0.17** | 0.0208±0.0014 | 0.0178±0.0136 | 0.0781±0.0066 | 0.0724±0.0064 | 0.0212±0.0097 | 388.0 (387.2, 388.8) |

pimpleFoam's provisional bar ($\varepsilon_{OF}$ + 0.01, `o007-of-consistent`): 0.115, 0.189, 0.196, 0.145, 0.082.

## Conclusion
- Refining $x$ as well brings $\mathrm{Re}_\tau$ to −1.1 % of the DNS and cuts $\varepsilon_{U^+}$ and $\varepsilon_{u'^+}$ by about 3x
  compared with 40 x 50 x 60.
- $v'$ and $w'$ stay at 0.07–0.08.
- Both refined meshes pass every quantity of the provisional bar with $2\sigma$. 80 x 50 x 60 costs ~2x the cells **and** ~1.4x the steps
  per eddy turnover (the CFL limit), so ~3x more than 40 x 50 x 60.
- Convergence is not monotone: $\mathrm{Re}_\tau$ goes 390.6 → 405.4 → 388.0. That is typical of LES, where numerical and model errors
  partly cancel.
- One realisation each.
