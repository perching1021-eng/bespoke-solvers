# Temporal (wavefront/diamond) blocking across time steps or RK stages: not applicable

- **Category:** 4
- **Kind:** anti-pattern (dead end for this solver class)
- **Evidence level:** claimed (structure of the algorithm; literature on temporal blocking)
- **Novelty:** established (wavefront and diamond tiling for explicit stencil iterations)
- **Status:** rejected for channel395: every RK stage ends in a global pressure solve, so there is no chain of purely local stencil updates to block in time
- **Predicted gain for channel395:** none, for the projection method as designed. It could only apply to a sub-step without a global solve (e.g. several explicit
  passive-scalar sub-steps), and we have none.

## Idea
Temporal blocking updates a tile through several time levels while it is in cache (wavefront, or diamond tiling across cores). It works when each update depends only on
a bounded neighbourhood of the previous level, as in Jacobi or explicit wave stencils.

## When it applies (preconditions)
Several consecutive **local** stencil updates with no global coupling between them. Incompressible projection methods violate this: the pressure Poisson solve after
every stage couples all cells, so each stage needs the whole field before the next can start.

**In `counterflow2d` the condition holds:** the 11 transport stages of a step are purely local, and the pressure is solved once at the end. Two forms are possible:
- *In cache:* already done another way. A few scalars at a time go through all stages (`scalar_cache`).
- *Between ranks:* halos of width $k$ and one exchange per $k$ stages. **Not worth it.** On 200x80 with 32 ranks all stages together send 44 messages per rank of 0.5 µs, 22 of 2786 µs per step (0.8 %, PROJECTED,
  `bench/model/counterflow2d.py`), so even $k\to\infty$ saves less than 1 %. The halo time there is bytes, and wide halos send at least as many and compute the overlap twice. Halving the bytes with 32-bit stages (A-077) is the
  right attack. Look again only where messages are much dearer than assumed (2 µs between nodes).

## Expected gain and why
Not applicable in channel395. For memory traffic within one stage, see [fused-rk-stage-kernel](fused-rk-stage-kernel.md).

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
