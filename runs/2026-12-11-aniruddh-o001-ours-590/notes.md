## Question
O-001/T-017: the $\mathrm{Re}_\tau = 590$ hold-out (ADR-0007 B3). The same solver and settings, with the grid and flow rate derived by
`cases/channel395/grid_policy.py`, nothing tuned. Does it meet the absolute 395 bar (ADR-0003)?

## Setup
- Grid **60×76×90** (`grid_policy.py --re 590 --nz395 60`: from the 40×50×60 395 grid; $\Delta x^+$ 39.3, $\Delta z^+$ 13.1, first cell
  $\Delta y^+$ 3.75), `case.Ubulk = 0.21907` (the DNS bulk velocity), $\nu = 2\times10^{-5}$, WALE, `time.cfl = 1.0` (A-007).
- A-007 binary (`0b2fd87-dirty`, results/build-a006), 2 ranks × 12 threads (oversubscribed; accuracy only).
- Stage 1 (`results/o001/s1`): laminar + noise (0.3) to $t = 1366$ (14000 steps), no statistics. Transition by $t \approx 200$.
- Stage 2 (`results/o001/s2`, this record): restart, 2032 steps (~200 time units) buffer, then statistics every 20 steps over
  $t = 1562$–3550 (1988 time units, 25.1 eddy turnovers), with halves. 22346 steps, mean $\Delta t$ 0.0977 (0.063–0.122).
- `compare.py --ref cases/channel395/reference/data-590 --re-target 590 --halves` (MKM `chan590`, $\mathrm{Re}_\tau$ 587.19).

## Result
| $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | $-\overline{u'v'}^+$ | $\mathrm{Re}_\tau$ (halves) |
|---|---|---|---|---|---|
| 0.0713±0.0005 | 0.0962±0.0058 | 0.0421±0.0018 | 0.0680±0.0066 | 0.0302±0.0039 | 631.1 (631.5, 630.6) |

Bar (ADR-0003, PR #16): 0.115, 0.189, 0.196, 0.145, 0.082; $\mathrm{Re}_\tau$ relative error ≤ 0.136. Every $\varepsilon_q + 2\sigma_q$ is
below its bar, and the $\mathrm{Re}_\tau$ error against 590 is 0.070. **The hold-out passes.** The $u'^+$ peak is 2.79 at $y^+ = 10.6$.

## Conclusion
- The 590 hold-out meets the absolute bar with the derived grid and nothing retuned.
- $\mathrm{Re}_\tau$ is 7.5 % above the DNS's 587.19 (at the DNS flow rate). On 40×50×60 at 395 the excess was about 5 % over the value
  expected at the tutorial's flow rate. The friction overshoot grows with $\mathrm{Re}_\tau$ at fixed wall-unit resolution. Worth watching;
  the bar allows it.
