## Question
A-009 (symmetric with A-006, orch's PR #15 review): what is the largest pimpleFoam $\Delta t$ whose statistics stay within its own
$2\sigma$ of the stock $\Delta t = 0.2$? A fair cost comparison (ADR-0005) gives OpenFOAM the step-size treatment our solver got.

## Setup
- Stock v2606 `periodicPlaneChannel`, consistent initial field (`run_accuracy.sh 4 TAG` with `DT=0.3` or `DT=0.4`, `T_HALF=600`), 4 ranks
  `simple (1 2 2)`. Nothing else changed (PISO mode, `nOuterCorrectors 1`).
- $t = 0$–1800. `fieldAverage` halves (600, 1200] and (1200, 1800]. `to_profile.py --start 600 --times 1200 1800`, force-based $u_\tau$.
- References: $\Delta t = 0.2$ (`o007-of-consistent`, window (1500, 4500]) and $\Delta t = 0.1$ (`o007-of-dt01`, (500, 1500]).
- $\mathrm{Re}_\tau$ uncertainty: the spread of 300-unit window means of the logged force (`forcing_retau.txt`). For $\Delta t = 0.2$
  it is sd 3.1 over 13 windows.

## Result
| $\Delta t$ | max Co | $\varepsilon_{U^+}$ | $\varepsilon_{u'^+}$ | $\varepsilon_{v'^+}$ | $\varepsilon_{w'^+}$ | $\varepsilon_{uv^+}$ | $\mathrm{Re}_\tau$ | vs $\Delta t = 0.2$ |
|---|---|---|---|---|---|---|---|---|
| 0.1 (`o007-of-dt01`) | | 0.087±0.002 | 0.171±0.039 | 0.170±0.026 | 0.146±0.012 | 0.071±0.068 | 350.8 | outside ($U^+$) |
| 0.2 (`o007-of-consistent`) | | 0.105±0.002 | 0.179±0.009 | 0.186±0.018 | 0.135±0.016 | 0.072±0.011 | 345.4 ± 0.9 | reference |
| 0.3 (`a009-of-dt03`) | 1.26 | 0.113±0.004 | 0.188±0.023 | 0.208±0.023 | 0.161±0.025 | 0.076±0.022 | 342.5 ± ~1.5 | outside ($U^+$) |
| 0.4 (`a009-of-dt04`) | 1.29 | 0.133±0.002 | 0.273±0.033 | 0.224±0.025 | 0.155±0.030 | 0.088±0.042 | 337.0 ± ~2.4 | outside ($U^+$, $u'^+$) |

($\mathrm{Re}_\tau$ for 0.3 and 0.4 is the mean of the four 300-unit windows over (600, 1800]. For 0.2 it is the 13 windows over
(600, 4500].)

## Conclusion
- pimpleFoam's $\mathrm{Re}_\tau$ falls monotonically with $\Delta t$ (350.8, 345.4, 342.5, 337.0: about −1 % per 0.1), and
  $\varepsilon_{U^+}$ rises (0.087 → 0.133). $\Delta t = 0.3$ is just outside $2\sigma$ on $U^+$ and on the trend. $\Delta t = 0.4$
  is clearly outside. This is the same verdict class as our own $\Delta t = 0.4$ in A-006.
- **The largest admissible pimpleFoam step is the stock 0.2.** The cost side of the scorecard uses the stock settings; no step-size
  handicap. Stock 0.2 is itself not fully converged ($\Delta t = 0.1$ is more accurate). The bar keeps the stock run (ADR-0003), which
  is consistent with the cost side.
- Not tried: `nOuterCorrectors 2` at $\Delta t = 0.4$. It roughly doubles the cost per step, which cancels the halved step count.
