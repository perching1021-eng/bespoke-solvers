## Question
O-009 / ADR-0007 gate B.3b: on a mesh refined by 1.5x in **every** direction from the scorecard mesh (40x50x60 → 60x76x90; same
grading 10.7028), is our solver no worse on any quantity and still within the ADR-0003 bar?

## Setup
- Build `results/build-a007` = PR #18 head `a3075ec`. 4 ranks x 1 thread.
- `time.cfl 1.0` (A-007); every other setting as the scorecard run `t017-z2-cfl10`. `run.json` config diff: only grid counts,
  `io.*`, `run.*`, `stats.*` and `time.steps`.
- Stage 1: laminar + noise, 12 000 steps to $t = 2044$. Stage 2: restart, 200 time units of buffer, then statistics over $(2243, 4299]$,
  i.e. 16.4 eddy turnovers, every 12 steps, with two halves. Mean $\Delta t \approx 0.17$.
- `compare.py --halves`, force-based $u_\tau$.

## Result
| mesh | $\varepsilon_{U^+}$ | $\varepsilon_{u'}$ | $\varepsilon_{v'}$ | $\varepsilon_{w'}$ | $\varepsilon_{uv}$ | $\mathrm{Re}_\tau$ | verdict |
|---|---|---|---|---|---|---|---|
| 40x50x60 (`t017-z2-cfl10`) | 0.056±0.002 | 0.066±0.012 | 0.068±0.005 | 0.072±0.007 | 0.021±0.010 | 401.9 | pass |
| **60x76x90 (this run)** | 0.052±0.001 | 0.089±0.008 | 0.040±0.004 | 0.062±0.007 | 0.015±0.006 | 400.6 | pass |

Gate B.3b (`bench/score.py` on the PR's branch):
- smallest refinement factor 1.5; config diff allowed;
- every quantity not significantly worse: U⁺ −0.004, v′ −0.027, w′ −0.010, uv −0.006;
- u′ +0.023, which is below the allowed $2\sqrt{\sigma^2+\sigma_\text{ref}^2} = 0.030$;
- the refined run passes the bar. **PASS.**

## Conclusion
The scorecard mesh is not passing by luck of the aspect ratio: refining every direction improves four of five quantities. u′ grows
within noise, and stays far inside its bar (0.105 vs 0.189 with $2\sigma$). Earlier, single-direction refinements were non-monotone in
U⁺ (z only: 0.025 → 0.056; then x: 0.021). That is why the gate requires refinement in every direction and tests "not significantly
worse".
