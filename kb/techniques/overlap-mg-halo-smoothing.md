# Overlapping multigrid halo exchanges with interior smoothing (anti-pattern at the target scale)

- **Category:** 5 (communication), 6 (synchronisation)
- **Kind:** anti-pattern (for $\ge 3\cdot10^5$ ranks); technique in the bandwidth range
- **Evidence level:** claimed (arXiv 1307.2036 and stencil-code practice); counts derived (A-037)
- **Novelty:** established
- **Status:** rejected for the latency range (removes nothing); idea for $10^3$–$10^5$
- **Predicted gain for channel395:** **0 messages, 0 synchronisations, 0 bytes removed** at any $p$ (`a037-comm-counts-v9`). It hides
  exposure only, and at $\ge 3\cdot10^5$ ranks there is almost no interior to hide behind.

## Idea
Smooth the boundary lines first, post the non-blocking exchange, smooth the interior lines, then wait and finish. The latency overlaps
with interior work.

## When it applies (preconditions)
- An interior that takes longer than the exchange. Ours at strong $10^6$ has 1 600 cells per rank on the finest level (about 32 y-lines). On every coarser level the "interior" is a few lines or none. At weak $3\cdot10^5$–$10^6$ (384 000 cells per rank) only the finest 2–3 levels have real interior, and the coarse levels' rounds stay exposed.
- Red-black ordering complicates it: the interior lines of one colour need the other colour's ghosts only at the boundary. That is possible, but it splits every sweep in two.

## Expected gain and why
- Exposure, not counts: v9's measured latency exposure is 1.108–1.137 (`o017-v9-mg-exposure-lab-12900k-2`). The best case would bring the fine-level part toward 0.
- In the bandwidth range ($10^3$–$10^5$ weak), the finest-level bytes could hide behind finest-level smoothing.
- Under the A-037 ranking rule (counts removed at $3\cdot10^5$–$10^6$) it scores zero.

## Costs and risks
- Splits `smoothPair` (A-030's wavefront) into boundary and interior. That may cost the A-030 byte savings on the fine level.
- No accuracy risk (bitwise identical if the line order within a colour does not matter, which it does not: lines of one colour are independent).

## Where seen
| Code | Where | Notes |
|---|---|---|
| arXiv 1307.2036 | halo overlap in stencil codes | |
| weather / climate dynamical cores | boundary-first, interior-while-communicating | |

## How to measure it in our code
`mg_k_ghosts_s` vs `mg_k_smooth_s` per level (`mg_g<l>_*` metrics) at the weak block on 4 ranks with `--inject-us`.

## Used in our solvers
No.

## References
- arXiv 1307.2036. https://arxiv.org/pdf/1307.2036
