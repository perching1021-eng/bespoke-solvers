# Communication-avoiding multigrid smoothing: 2-deep ghosts and interpolation into the ghosts

- **Category:** 5 (communication), 2 (linear solvers)
- **Kind:** technique
- **Evidence level:** claimed (Williams et al. SC12 / miniGMG; Singh, UCB/EECS-2012-258; Basu et al. WOSC 2014); counts derived from our code (A-037)
- **Novelty:** recent for geometric multigrid (deep ghost zones for smoothers are in miniGMG; we found no source for interpolating the correction into the ghost layer, so that part is **our idea**)
- **Status:** idea → queued (experiment task, A-037)
- **Predicted gain for channel395:** at $p = 3\cdot10^5$–$10^6$, multigrid exchanges per level per V-cycle go from 8 to 4 by the model's
  count (from 7 to 4 by the code's, which skips one exchange where $\phi$ starts at 0, A-023). Per step that is **−43 to −49 % messages,
  −43 to −49 % neighbour rounds (−37 to −40 % of the critical-path rounds by the model's count, which include the collectives' trees),
  −10 to −15 % network bytes**. Group and global collectives are unchanged (`a037-comm-counts-v9`).
  Done carefully, the result is **bitwise identical**.

## Idea
Our smoother is y-line red-black Gauss-Seidel with x and z neighbours on the right-hand side, and each colour sweep needs fresh ghosts
first. One V(2,1) cycle does 8 exchanges per level: 2 pairs (red, black) of pre-smoothing, 1 for the residual, 1 for interpolation and
1 pair of post-smoothing, i.e. $2(\nu_1+\nu_2)+2$ (`main.cpp` `MgHaloPlan`; 7 when $\phi$ starts at 0, A-023).

**Deep ghosts.** With ghosts 2 cells deep, one exchange covers a whole red-black pair. The red sweep also runs on the first ghost ring,
redundantly. It needs black values at depth 2, which the exchange supplied. The black sweep then runs on the interior with fresh red
values all around.

**The rhs in the ring.** The redundant red sweep on the ghost ring solves those columns' y-lines, so it also needs their right-hand
side: the neighbour's rhs one column deep. The rhs is fixed during a level visit but new every cycle on coarse levels (a fresh
restriction). So each visit starts with one exchange carrying the rhs ring, plus $\phi$'s 2-deep ghosts when $\phi \ne 0$. This takes
the slot A-023 skips today. On the finest level the rhs is the projection's divergence, the same for both cycles of a solve, so it is
sent once per solve. The Thomas factors depend on $j$ only (uniform x and z), so the ring uses the same ones.

**Interpolation into the ghosts.** After the coarse correction's own (depth-1) exchange, add the interpolated correction to the fine ghost
layers as well as the interior. The coarse ghosts are the neighbour's coarse values, so the formula and inputs are identical. If the
arithmetic order is the same, so are the bits. The fine ghosts are then already valid for post-smoothing, and the post pair needs no
exchange.

Per level per cycle: rhs ring + pre pair 1 (1), pre pair 2 (1), residual (1, 2-deep), interpolation (1), post pair (0), i.e. 4 exchanges
instead of 8 (the model's count) or 7 (the code's, with A-023's skip).

## When it applies (preconditions)
- A smoother whose sweep has a small dependency radius (here 1 cell in x and z; lines are whole in y because y is not decomposed).
- A local box at least 2 cells wide in x and z on the level. On narrower coarse levels, either fetch from second neighbours or fall back to 1-deep ghosts there.
- Corners: the 2-deep ring includes corner cells, so either the current x-then-z exchange (which carries corners) or 8-neighbour messages.

## Expected gain and why
- It attacks messages and neighbour synchronisations, which dominate ours at $\ge 3\cdot10^5$ ranks: 2 152–2 728 messages and 1 076–1 364 rounds per step, 98 % of them multigrid.
- **Before → after per step:**
  - strong $10^6$: messages 2 152 → 1 096, rounds 1 076 → 548;
  - weak $10^6$: 2 728 → 1 384, 1 364 → 692;
  - network MB 0.80 → 0.72 (strong) and 12.1 → 10.9 (weak).
- **Bytes** drop too: about 5.5–6.5 planes per level-visit instead of 6.5–7.5 (rhs 1 + pair 2 + residual 2 + interpolation 0.5, plus 2
  for $\phi$ when non-zero), because the post pair's two exchanges disappear and the 2-deep ones replace pairs of 1-deep ones.
- **In the code's convention** (7 exchanges where $\phi$ starts at 0, which is every coarse level), it is 7 → 4, i.e. −43 %. The
  `a037-comm-counts-v9` rows use the model's 8 → 4.
- **Redundant compute:** the red sweep covers $(b+2)^2/b^2$ of a $b\times b$ local box. On fine levels ($b \ge 30$) that is under 15 % of one colour sweep. On coarse levels it is large in ratio but tiny in absolute terms.
- Laptop: no visible gain (shared memory); it shows in mpicount's message counts at any rank count.

## Costs and risks
- Ghost storage 2 deep on every level, plus loop bounds that run one sweep on the ring. The A-030 fused `smoothPair` and A-031 `residualRestrict` must keep their wavefront order.
- Bitwise identity needs the redundant ring computed with exactly the neighbour's arithmetic (same line solve, same operand order). A bitwise test against the current solver at 4 and 8 ranks is the acceptance check.
- Mixed mode (A-016): the FP32 hierarchy gets the same treatment, and its residual stays FP64 on the finest level.

## Where seen
| Code | Where | Notes |
|---|---|---|
| miniGMG (Williams et al. SC12) | communication-avoiding smoother, deeper ghost zones, message aggregation | 3D, point smoothers, CPU and GPU |
| Singh, UCB/EECS-2012-258 | 4-deep ghost zones on GPU | trades redundant compute for fewer exchanges |
| Basu et al. WOSC 2014 | smoother + residual + restriction fused with deeper ghost zones (GSRB) | compiler-generated |

## How to measure it in our code
- `--mpicount`: p2p sends per step should drop by about half (job-354 blocks on 2x1x2; v7 x16 mesh).
- `mg_k_ghosts_s` timer and `mg_comm_s`.
- Bitwise compare of velocity and pressure after N steps against the current build, same layout.
- Perf at 4–8 ranks on d1 / lab-4: no regression expected beyond the redundant ring.

## Used in our solvers
Not yet.

## References
- S. Williams et al., "Optimization of geometric multigrid for emerging multi- and manycore processors", SC12. https://CRD.lbl.gov/assets/pubs_presos/sc12-mg.pdf
- A. Singh, "Optimizing multigrid on GPUs", UCB/EECS-2012-258. https://www2.eecs.berkeley.edu/Pubs/TechRpts/2012/EECS-2012-258.html
- P. Basu et al., "Converting stencils to accumulations for communication-avoiding optimization in geometric multigrid", WOSC 2014. https://CRD.lbl.gov/assets/pubs_presos/wosc14chill.pdf
