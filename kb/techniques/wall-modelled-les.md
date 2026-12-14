# Wall-modelled LES (WMLES): stop resolving the viscous wall layer

- **Category:** 1, 3
- **Kind:** technique
- **Evidence level:** claimed (WMLES literature; log-layer mismatch is the known coarse-grid failure, e.g. PRFluids 2, 104601)
- **Novelty:** established (in channel flow at high $\mathrm{Re}_\tau$; at 395 the wall layer is a large part of the channel)
- **Status:** a-priori probe killed (A-047, `a047-wm-apriori`): with a log law and zero fluctuations below $y^+ = 30$, $u'^+$, $w'^+$ and $uv^+$ ε are 0.44 / 0.31 / 0.30 against bars of 0.19 / 0.145 / 0.082. A wall model would have to reproduce the near-wall fluctuation profiles. Research only
- **Predicted gain for channel395:** cell ratio and Δt together. $n_y$ 50 → ≈ 24–30 and $\Delta x^+ \approx 80$–100: cells ×0.25–0.5; the first cell
  does not limit Δt today (it is convective and x-limited), but the coarser $\Delta x$ raises Δt ×1.5–2. Potentially ×3–6 on the headline. Probability ≤ 0.1.

## Idea
Replace the no-slip resolved wall layer by a wall-stress model (equilibrium log law or an ODE model) applied at the first off-wall
points, with a coarse near-wall grid.

## When it applies (preconditions)
- The gates must tolerate an unresolved wall layer. ε is an $L_2$ error **uniform in $y/\delta$** (cell-ratio.md), so $y^+ < 30$ ($y/\delta < 0.076$)
  carries about 8 % of the weight. The bars are loose (pimpleFoam's ε + 0.01: $U^+$ 0.115, $u'^+$ 0.189, $v'^+$ 0.196, $w'^+$ 0.145, $uv^+$ 0.082).
- B.3b (refinement must not worsen) is hard for WMLES, whose errors are notoriously non-monotone in resolution (log-layer mismatch).
- $\mathrm{Re}_\tau = 395$ is a low Reynolds number for WMLES: the outer flow is not far from the wall.

## Expected gain and why
Bound: cells (and Δt through Δx). Largest possible lever, lowest probability.

## Costs and risks
E ≈ 10 agent-days; the 590 hold-out and B.3b are the likely failures; Prof. Konduri's correctness check is the mean profile.

## How to measure it in our code
**Cheapest probe (a-priori, no solver change):** take existing profiles (C1 R1–R5, 60×76×90) and recompute each gate ε with the
$y^+ < 30$ band replaced by (a) the DNS (perfect wall model) and (b) a log-law profile with zero fluctuations. If (b) still clears the bars
by a margin, the gates tolerate a wall model and the card is worth an experiment task.

## References
- Log-layer mismatch in WMLES: https://link.aps.org/accepted/10.1103/PhysRevFluids.2.104601
- WMLES on coarse grids: https://www.arxiv.org/pdf/1810.05213
