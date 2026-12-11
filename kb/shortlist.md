# Technique shortlist: what to try next, ranked

Maintained by the `/scout` skill (`.claude/skills/scout/SKILL.md`). One row per technique card in `techniques/`. Re-rank whenever a
new measurement changes a cost fraction. The top rows that aren't queued yet should become experiment tasks.

## Scoring
For each row:
- $G$: predicted fraction of time-to-solution saved at the scale named in the row, from a measured cost fraction (Amdahl). For example,
  if the transposes are 30 % of a step and the technique halves them, then $G = 0.15$.
- $C$: confidence. 0.25 = claimed elsewhere on a different problem; 0.5 = claimed on a similar problem (FFT or finite-difference
  channel or box turbulence); 1 = measured in our code.
- $E$: effort in agent-days (1, 2, 5, 10).
- $R$: accuracy risk. 1 = none (bitwise or round-off); 0.7 = changes numerics but should pass the ADR-0003 gate; 0.4 = might fail it.

$$\text{score} = \frac{G \cdot C \cdot R}{E}$$

Break ties by the option that is cheapest to reverse. Items that only pay off on hardware we don't have, or at a scale we can't run
yet, go in the second table with the phase in which they can be tried.

## Now (laptop, and the cluster once available)
| Rank | Card | Novelty | Bound | Scale | $G$ | $C$ | $E$ | $R$ | Score | Status |
|---|---|---|---|---|---|---|---|---|---|---|

## Later phases / other hardware
| Card | Novelty | Bound | Needs | Phase | Note |
|---|---|---|---|---|---|
