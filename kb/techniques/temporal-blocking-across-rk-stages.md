# Temporal (wavefront/diamond) blocking across time steps or RK stages: not applicable

- **Category:** 4
- **Kind:** anti-pattern (dead end for this solver class)
- **Evidence level:** claimed (structure of the algorithm; literature on temporal blocking)
- **Novelty:** established (wavefront and diamond tiling for explicit stencil iterations)
- **Status:** rejected: every RK stage ends in a global pressure solve, so there is no chain of purely local stencil updates to block in time
- **Predicted gain for channel395:** none, for the projection method as designed. It could only apply to a sub-step without a global solve (e.g. several explicit
  passive-scalar sub-steps), and we have none.

## Idea
Temporal blocking updates a tile through several time levels while it is in cache (wavefront, or diamond tiling across cores). It works when each update depends only on
a bounded neighbourhood of the previous level, as in Jacobi or explicit wave stencils.

## When it applies (preconditions)
Several consecutive **local** stencil updates with no global coupling between them. Incompressible projection methods violate this: the pressure Poisson solve after
every stage couples all cells, so each stage needs the whole field before the next can start.

## Expected gain and why
Not applicable here. For memory traffic within one stage, see [fused-rk-stage-kernel](fused-rk-stage-kernel.md).

## Costs and risks
n/a.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| (stencil literature) | | multicore wavefront diamond blocking, arXiv:1410.3060; limits with sparse sources, arXiv:2010.10248 |

## How to measure it in our code
n/a.

## Used in our solvers
No.

## References
- T. Malas et al., "Multicore-optimized wavefront diamond blocking for optimizing stencil updates", arXiv:1410.3060.
