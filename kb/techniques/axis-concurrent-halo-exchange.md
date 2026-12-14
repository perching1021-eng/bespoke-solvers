# Axis-concurrent halo exchange (x and z posted together where no corner is read)

- **Category:** 5 (communication)
- **Kind:** technique
- **Evidence level:** claimed (standard practice; persistent-request gains in Collom et al., arXiv 2508.13370 and its thesis); counts derived (A-037)
- **Novelty:** established
- **Status:** idea
- **Predicted gain for channel395:** each multigrid exchange today is x, then z (2 neighbour rounds, 4 messages). Posting both axes at once
  where no corner value is read (the sweeps and the residual: 7 of 8 exchanges) gives **−43 % neighbour rounds (−32 to −35 % of the
  critical-path rounds)** per step at every $p$.
  Messages and bytes are unchanged (`a037-comm-counts-v9`). Bitwise identical.

## Idea
Ours sends z planes with the x ghosts included "so corners are right" (`poisson_mg.hpp`). Only the bilinear interpolation reads corners;
the line smoother and the residual use the 5-point x-z stencil. For those exchanges, post the 4 receives and 4 sends together and wait
once. Interpolation keeps the 2-phase order, or sends 4 extra corner messages.

Companion: persistent requests (`MPI_Send_init` / `MPI_Start`) per level and direction cut per-message software overhead. That is a
constant, not a count, so it is not ranked here.

## When it applies (preconditions)
- Stencils without diagonal coupling in the decomposed directions (ours: smoother and residual).
- **Conflicts with** [communication-avoiding-mg-smoothing](communication-avoiding-mg-smoothing.md): 2-deep ghosts include corner cells. With CA the remaining exchanges need corners: 8 messages in 1 round, or 4 in 2.

## Expected gain and why
- **Bound:** neighbour synchronisation rounds (latency chain length), not message count.
- **Before → after per step:**
  - strong $10^6$: 1 076 → 614 rounds;
  - weak $10^6$: 1 364 → 776 rounds.
- With CA as well, the choice is fewer messages (CA, 2 rounds per exchange) or fewer rounds (8 messages, 1 round). The counts say CA first.

## Costs and risks
- About 30 lines in `PoissonMG::ghosts` (a flag for whether corners are needed).
- No accuracy risk.
- The x faces are strided (packed); that does not change.

## Where seen
| Code | Where | Notes |
|---|---|---|
| Comb benchmark (Collom, Burmark, Pearce, Bienz 2025) | persistent / partitioned stencil exchanges | packs, then all directions at once |
| most stencil codes | 6-direction concurrent exchange with diagonal messages when needed | |

## How to measure it in our code
- `mg_k_ghosts_s`, and `mg_comm_s` at 4–8 ranks with `--inject-us` (makes round counts visible on one node).
- Bitwise compare.

## Used in our solvers
Not yet. A-023 already pairs the two sides of one axis (`exchange2`).

## References
- E. Collom et al., "Persistent and partitioned MPI for stencil communication", arXiv 2508.13370. https://arxiv.org/html/2508.13370v1
