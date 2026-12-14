# Node-aware placement of the x-z rank grid (halo traffic)

- **Category:** 5 (communication, topology-aware placement)
- **Kind:** technique
- **Evidence level:** claimed (Gropp 2019 "Nodecart"; Niethammer & Rabenseifner EuroMPI 2018; arXiv 2005.09521); counts derived (A-037)
- **Novelty:** established
- **Status:** idea (needs a multi-node machine to measure; the model can carry it now)
- **Predicted gain for channel395:** with each node holding a compact $6\times8$ block of the x-z rank grid, only node-boundary
  faces cross the network. That is **−71 % network messages and −71 % network bytes** per step at every $p$, against MPI's default
  placement (`a037-comm-counts-v9b`). Synchronisations are unchanged, but most become intra-node. It does not change the numerics
  (bitwise identical).
  - **ASSUMPTION: 48 ranks per node** (orch 13:12 UTC). It holds until the cluster is known (O-002), like the network's $\alpha$ and
    $\beta$. With $b_x \times b_z$ ranks per node the off-node share is $(b_x + b_z)/(2 b_x b_z)$ against the default's
    $(2n + 2)/(4n)$ for $n = b_x b_z$: $4\times4$ (16) −53 %, $6\times8$ (48) −71 %, $8\times8$ (64) −75 %, $8\times16$ (128) −81 %.
  - v9 (`a037-comm-counts-v9`) quoted −85 %. That counted every neighbour message as crossing the network, which is the count for one
    rank per node, not for MPI's default order (corrected in v9b).

## Idea
Ours decomposes x and z ($p_x \times 1 \times p_z$), and every multigrid exchange talks to 4 neighbours. `MPI_Cart_create(reorder=1)`
is allowed to remap ranks, but many MPI libraries ignore it, and ours passes `reorder = 0` (`core/decomp.cpp`). Ranks are then row-major,
$z$ fastest, so with $p_z \ge 48$ a node holds a $1\times48$ strip in $z$. Every $x$ neighbour is off-node, and so are the strip's two
$z$ ends: 98 of 192 messages per exchange.

Build the mapping ourselves:
- `MPI_Comm_split_type(MPI_COMM_TYPE_SHARED)` gives the node and the rank within it;
- choose a node block $b_x \times b_z$ close to square;
- tile the global $p_x \times p_z$ grid with node blocks;
- create the communicator in that order.

Network-crossing neighbour messages per node per exchange: $2b_x + 2b_z$ out of $4 b_x b_z$, i.e. 28 of 192 for $6\times8$ (default: 98 of 192).

## When it applies (preconditions)
- Several ranks per node (always, with flat MPI on many-core nodes).
- Halo-dominated traffic: ours after ADR-0009, where 98 % of messages are multigrid halos.
- $p_x, p_z$ divisible by the node block, or a remainder handled by a ragged last block.

## Expected gain and why
- **Bound:** network messages and network bytes (NIC injection, bisection), not the per-rank count.
- **Before → after per step** (network-crossing; 48 ranks per node ASSUMED; bytes at the message fraction, equal faces assumed):
  - strong $10^6$: 1 098 → 314 messages (of 2 152), 0.41 → 0.12 MB;
  - weak $10^6$: 1 392 → 398 messages (of 2 728), 6.2 → 1.8 MB.
- In the bandwidth range ($10^3$–$10^5$, where v9's network share is mostly multigrid bytes) this is the largest lever on the list.
- At $\ge 3\cdot10^5$, intra-node exchanges still cost shared-memory latency (0.3–1 µs) but no NIC.
- Combined with the agglomeration schedule ([mg-agglomeration-schedule](mg-agglomeration-schedule.md)): the first 2–3 agglomeration steps ($2\times2$ groups inside a $6\times8$ block) become intra-node.

## Costs and risks
- About 50 lines in `core/decomp`: node detection and the block mapping. Hardware-dependent parameters (node block shape) are runtime config or derived from the node size (CLAUDE.md rule 10).
- Process-grid autotune (A-003, A-015) must score grids with node blocks that tile.
- No accuracy risk.
- On the desktops (1 node) nothing to measure. The counts are certain; the time gain needs O-002's cluster.

## Where seen
| Code | Where | Notes |
|---|---|---|
| Nodecart (Gropp 2019) | node-aware `MPI_Cart_create` replacement | shows MPI implementations' `reorder` often does nothing |
| Niethammer & Rabenseifner, EuroMPI 2018 | `MPIX_Cart_weighted_create` | multi-level Cartesian mapping |
| arXiv 2005.09521 | process-to-node mapping for stencils | |

## How to measure it in our code
- **Now:** in the model, `geometry.step` with a node-local fraction for the 4 neighbours (test 7 already has `node_local="x"`; extend to a 2D block).
- **On a cluster:** mpicount with the rank-to-node map, plus inter-node bytes per step and perf at $\ge 2$ nodes.

## Used in our solvers
Not yet.

## References
- W. Gropp, "Using node and socket information to implement MPI Cartesian topologies", Parallel Computing 85 (2019).
- C. Niethammer, R. Rabenseifner, "An MPI interface for application and hardware aware Cartesian topology optimization", EuroMPI 2018. https://fs.hlrs.de/projects/par/mpi/EuroMPI2018-Cartesian/EuroMPI2018_Niethammer+Rabenseifner_ML-Cartesian_software-docu.pdf
- arXiv 2005.09521 (process mapping for stencil codes). https://arxiv.org/pdf/2005.09521
