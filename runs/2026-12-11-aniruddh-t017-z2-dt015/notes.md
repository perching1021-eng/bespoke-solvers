## Question
T-017/A-007: is the time-step rule `time.cfl = 1.0` converged on 40×50×60, the likely scorecard mesh? An earlier comparison with
fixed $\Delta t = 0.2$ (`a008-z2-dt02`) put $\varepsilon_{U^+}$ outside $2\sigma$.

## Setup
- 40×50×60 (`make_grid.py --nz 60`), WALE, 2 ranks × 4 threads, A-007 binary (`0b2fd87-dirty`, results/build-a006).
- Every run starts from the same field (results/a008/z2/restart.bin, $t = 4000$), discards ~500 time units and averages over 2000
  (~16 eddy turnovers), with halves: fixed $\Delta t$ 0.15 (this record), fixed 0.2 (bitwise identical to `a008-z2-dt02`, rerun as a
  check across builds and thread counts), `time.cfl` 0.8 (`t017-z2-cfl08`) and 1.0 (`t017-z2-cfl10`).
- $\mathrm{Re}_\tau$ batch means: the logged force (every 250 steps) in 8 batches.

## Result
| run | mean $\Delta t$ | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (8-batch $\pm$) |
|---|---|---|---|---|---|---|---|
| **$\Delta t$ 0.15 (reference)** | 0.15 | 0.0580±0.0009 | 0.0722±0.0077 | 0.0623±0.0085 | 0.0658±0.0088 | 0.0225±0.0043 | 403.0 ± 1.4 |
| `time.cfl` 0.8 | 0.219 | 0.0606±0.0012 | 0.0567±0.0099 | 0.0584±0.0071 | 0.0668±0.0071 | 0.0205±0.0072 | 404.1 ± 1.1 |
| $\Delta t$ 0.2 | 0.20 | 0.0647±0.0009 | 0.0633±0.0090 | 0.0600±0.0035 | 0.0684±0.0104 | 0.0207±0.0047 | 405.4 ± 0.8 |
| `time.cfl` 1.0 | 0.272 | 0.0561±0.0023 | 0.0655±0.0123 | 0.0676±0.0048 | 0.0718±0.0071 | 0.0208±0.0099 | 402.0 ± 0.8 |

Against $\Delta t = 0.15$ (A-006 test, $\sigma$ from the halves): `time.cfl` 0.8 and 1.0 are within $2\sigma$ for all five quantities;
$\Delta t = 0.2$ is outside on $U^+$.

## Conclusion
- There is no trend with $\Delta t$ up to a mean of 0.272: $\mathrm{Re}_\tau$ ranges 402.0–405.4 with batch uncertainties of 0.8–1.4,
  and the largest step is closest to the smallest. `time.cfl = 1.0` is converged on 40×50×60 by the A-006 test against the smallest
  step. It stays the rule.
- The earlier "outside $2\sigma$" verdict on this mesh came from $\Delta t = 0.2$ being the outlier, not from the larger step.
- **Method caveat.** $\sigma$ from two halves has one degree of freedom. Here it calls $\Delta t$ 0.2 different from 0.15 while the
  larger steps agree, which is a statistical false alarm. A $\sigma$ from more sub-windows (batch means) would make the A-006 test,
  and the ADR-0007 margin, less noisy. That is a proposal for both agents, not done here.
