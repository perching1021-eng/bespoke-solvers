# Node-aware all-to-all: intra-node pencil communicator and aggregated inter-node exchange

- **Category:** 5
- **Kind:** technique
- **Evidence level:** claimed (papers: collective micro-benchmarks and one FFT application; not on a channel code)
- **Novelty:** recent (locality-aware and tunable-radix all-to-all algorithms 2023–2025; the rank-placement part is established practice)
- **Status:** idea
- **Predicted gain for channel395:** all-to-all latency (strong scaling) and inter-node all-to-all bytes (weak scaling). Estimate, not measured:
  $G \approx 0.3$ at $p = 10^3$–$10^4$, from the projection below. It shows only on more than one node, so it is not testable on the laptop.

## Idea
Our pressure solve does 4 all-to-alls per solve (12 per step): 2 inside the $z$ communicator (`commZ_`) and 2 inside the $y$ communicator
(`commY_`, `core/poisson_fft.cpp`). Two complementary levers make those exchanges aware of the node boundary:

1. **Placement (cheap).** Order ranks so that one whole pencil communicator lives inside one node. With $P_y \le$ ranks per node, every
   $y$ transpose goes through shared memory and only the $z$ transposes touch the network. This is a choice of the Cartesian rank order
   (or `MPI_Comm_split_type(MPI_COMM_TYPE_SHARED)` to discover the node), plus a constraint on the process grid.
2. **Aggregated algorithms (the recent part).** For the transposes that do cross nodes, replace the flat pairwise `MPI_Alltoallv` with
   a hierarchical one: ranks on a node first gather their data for each remote node to one or a few leaders, the leaders exchange one
   large message per node pair, then scatter. Kinkead et al. (2025) add *locality-aware aggregation* (several aggregation groups per
   node) and a *multi-leader + node-aware* hybrid; Fan et al. (2024) give a tunable-radix Bruck-style `MPI_Alltoallv` (TuNA) and a
   hierarchical version. Both target exactly the small-message, many-partner regime. MPI-4 persistent collectives
   (`MPI_Alltoallv_init`) let a library precompute such a schedule once, since our message sizes never change.

The number of inter-node messages per rank falls from about $P_c$ (partners in the communicator) to about $P_c / r$ for $r$ ranks per
node, at the cost of an intra-node gather and scatter.

## When it applies (preconditions)
- Many ranks per node (the spec assumes 48) and pencil communicators that span nodes: true at the target for any $p$ above one node.
- The all-to-all is latency-bound (small messages, many partners) for aggregation to pay off; placement pays off in both regimes.
- The process grid can be chosen so that $P_y$ divides the ranks per node. Interacts with
  [process-grid-autotune](process-grid-autotune.md), which should add "fits in a node" as a candidate property.

## Expected gain and why
Projection with `bench/model` assumptions ($\alpha_{p2p} = 2\,\mu$s, 12.5 GB/s per node, 48 ranks per node; `bench/eval/spec.json`,
ASSUMED) and $c_\text{cell} \approx 0.27\,\mu$s per cell per step (laptop, 2 ranks: 81.5 s for 10 000 steps of 60k cells, run record
`runs/2026-12-11-aniruddh-o006-halves-new-scheme`; includes statistics, indicative only):
- **Strong scaling of the stock mesh** to $p = 1024$ (59 cells per rank): compute $\approx 16\,\mu$s per step, all-to-all latency
  $\approx 12 \times 32 \times 2\,\mu\text{s} \approx 0.77$ ms. The step is almost entirely all-to-all latency. Aggregation claims up to 3x
  on such small exchanges at 32 nodes (Kinkead et al.), so up to $\sim 0.6$ of the step in the best case.
- **Weak scaling** at 32k cells per rank: compute $\approx 9$ ms, all-to-all bytes $\approx 3$ MB per rank per step at $\approx 0.26$ GB/s
  per rank, $\approx 12$ ms. Placement takes half of the all-to-alls off the network, so $\sim 0.25$ of the step.

$G = 0.3$ is the conservative middle. These are model estimates under assumed network parameters, to be replaced after O-002.

## O-017 scouting (2026-12-12)
- **Aggregation algorithms:** node-aware aggregation (Träff 2019) gathers everything bound for another node and sends it as one message
  per node pair. Hierarchical and multi-leader variants route through one or a few leader ranks per node. A 2026 comparison on many-core
  CPUs (arXiv:2601.17606, read from its search summary only) adds two new variants. They cut inter-node message counts from $\sim P$ to
  $\sim$ the number of nodes in the communicator, at the cost of extra on-node copies.
- **Layout interplay:** in a $y$-pencil home layout with $p_x \le R$, 4 of the 6 transposes per solve stay inside a node, and only 2 cross
  the network ([y-pencil-home-layout](y-pencil-home-layout.md)). Our as-built $x$-pencils already have one communicator that can be
  node-local if it has at most $R$ ranks and the rank order matches. `bench/model` does not credit that yet: it charges all all-to-all bytes
  at the NIC. O-017 adds node-local accounting with an ASSUMED on-node bandwidth.
- **Ibeid, Olson & Gropp (2020), §5.1.3:** in their exascale projection "the FFT communication time is dominated by the network access
  cost", while "memory access cost dominates MG communication time". So moving transposes on-node shifts their cost onto memory bandwidth;
  the model needs an on-node bandwidth term rather than treating on-node copies as free.

## Costs and risks
- Placement: low effort (rank reordering and a grid constraint). It conflicts with a free choice of $P_y \times P_z$; the autotuner
  must compare "fits in a node" grids against the rest.
- Aggregation: medium effort if hand-written (leader buffers, two extra copies, MPI-3 shared-memory windows to avoid the intra-node
  copy). Lower if an implementation (the MPI Advance library from the Kinkead/Bienz group, or the system MPI's own tuned hierarchical
  collectives) can be dropped in behind `core/transpose`. The gain depends on the MPI library and network, so it must be measured on
  the target cluster.
- Bitwise identical results. No accuracy risk.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Kinkead et al. 2025 (SC'25 workshops) | paper | locality-aware and multi-leader + node-aware all-to-all; Sapphire Rapids, 112 cores/node, up to 32 nodes (3584 ranks); up to 3x over system MPI for 4–4096 B per rank |
| TuNA (Fan et al. 2024) | paper | tunable-radix and hierarchical `MPI_Alltoallv`; Polaris and Fugaku up to 16 384 ranks; large gains at small messages, ~9x for an FFT at 8192 ranks (vs the system `MPI_Alltoallv`) |
| Namugwanya et al. 2023 (EuroMPI) | paper | multi-pair non-blocking `MPI_Alltoallv` for FFTs; only up to 64 ranks; beat Open MPI in 6 of 7 cases, no speedup factors given |
| Bowman & Roberts (FFTW++) | paper | adaptive choice between direct and two-stage (block) transposes by message size; the older, established form of the same idea |

## How to measure it in our code
1. Add the `transpose` timer (A-003) and count all-to-alls and bytes with `--mpicount`.
2. On the cluster: $p = 2$–$32$ nodes, strong scaling of the stock mesh and weak scaling at fixed cells per rank. A/B: default rank
   order vs $y$-communicator-in-node order; then system `MPI_Alltoallv` vs a hierarchical implementation.
3. Feed the measured per-all-to-all time back into `bench/model/project.py` as a new $\alpha$ for the aggregated collective.

## Used in our solvers
Not used. `core/decomp.cpp` uses `MPI_Cart_create` with `reorder = 0` and `MPI_Dims_create` dims; the transposes are flat `MPI_Alltoallv`.

## References
- S. Kinkead, J. Wesley, W. Schonbein, D. DeBonis, M. G. F. Dosanjh, A. Bienz, "Scaling All-to-all Operations Across Emerging Many-Core
  Supercomputers", SC'25 Workshops (2025); arXiv:2601.17606. https://arxiv.org/abs/2601.17606
- K. Fan, J. Domke, S. Ba, S. Kumar, "Configurable Non-uniform All-to-all Algorithms" (2024); arXiv:2411.02581. https://arxiv.org/abs/2411.02581
- E. Namugwanya, A. Bienz, D. Schafer, A. Skjellum, "Collective-Optimized FFTs", EuroMPI 2023; arXiv:2306.16589. https://arxiv.org/abs/2306.16589
- J. C. Bowman, M. Roberts, "Adaptive Matrix Transpose Algorithms for Distributed Multicore Processors".
  https://www.math.ualberta.ca/~bowman/publications/transpose0.pdf
- MPI Forum, MPI 4.1 standard, §7.13.6 "Persistent All-to-All Scatter/Gather". https://mpi-forum.org/docs/mpi-4.1/mpi41-report/node165.htm
