# Hybrid MPI + OpenMP (fewer ranks per node)

- **Category:** 5 (parallel decomposition)
- **Kind:** technique
- **Evidence level:** claimed (Vlasov–Poisson at scale, arXiv 1903.00308; multicore temporal-blocking studies, arXiv 0912.4506 and 1006.3148); counts derived (A-037)
- **Novelty:** established
- **Status:** idea (large effort: no OpenMP in the solver kernels today)
- **Predicted gain for channel395:** with $t$ threads per rank the rank count drops $t$-fold. Per-node network messages fall like
  [node-aware-halo-placement](node-aware-halo-placement.md) (only node-boundary faces), and **global collective depth** drops by
  $\log_2 t$ (−3.6 rounds of $\approx 20$ for $t = 12$). Agglomeration steps drop by $\log_4 t$ (−1.8 of 8). Per-rank counts per step are
  otherwise the same structure (A-037).

## Idea
One MPI rank per socket or NUMA domain, threads inside. Intra-node halos become shared-memory reads, and the rank grid shrinks, so
every $\log p$ term shrinks.

## When it applies (preconditions)
- Kernels threaded with OpenMP (`#pragma omp parallel for` over x-z lines). **Ours has none:** `grep -c "pragma omp"` gives 0 in `poisson_mg.cpp` and `channel.cpp` (A-034 uses `omp simd` only). So every kernel needs threading: smoother, residual, transfers, momentum RHS, WALE, projection.
- NUMA-aware first touch.

## Expected gain and why
- **Network messages:** about the node-aware fraction, $(2b_x + 2b_z)/(4 b_x b_z)$ per node, if each node's threads hold one block.
- **Over node-aware placement it adds:**
  - fewer global collective rounds ($\log_2 t$);
  - fewer agglomeration steps;
  - smaller per-message software overhead in aggregate.
- **It costs:** thread synchronisation per sweep (barriers 6–8 times per level per cycle), the very latency we want removed, now inside the node.
- The literature is mixed. Inter-node volume stays the same; one rank per socket did best in one Jacobi study, and one rank per node was clearly worse in another.

## Costs and risks
- Effort $E \approx 5$: thread every kernel, test bitwise against the MPI-only build (red-black lines are independent, so it is feasible).
- Hardware-dependent thread counts are runtime config (rule 10).

## Where seen
| Code | Where | Notes |
|---|---|---|
| semi-Lagrangian Vlasov–Poisson (arXiv 1903.00308) | hybrid vs flat MPI | intra-node comm removed, inter-node volume unchanged, larger messages |
| distributed Jacobi with temporal blocking (arXiv 1006.3148, 0912.4506) | 1 rank per socket vs per core | NUMA placement decides |

## How to measure it in our code
After threading: 1×$t$ vs $t$×1 on one desktop (bitwise and perf), then rank counts on a cluster.

## Used in our solvers
No.

## References
- arXiv 1903.00308. https://arxiv.org/pdf/1903.00308
- arXiv 1006.3148. https://arxiv.org/pdf/1006.3148
- arXiv 0912.4506. https://arxiv.org/pdf/0912.4506
