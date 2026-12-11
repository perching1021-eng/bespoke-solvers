# Run: t019-projection (T-019)

**Question:** what does each code's measured communication (O-004) mean at $10^3$–$10^5$ ranks, once the projection uses the real
subdomain geometry and the same physical problem for both codes? Which resource bounds each code, and how much does that depend on
the assumed network?

**Inputs (all measured, no new runs):**
- the O-004 mpicount records (`o004-mpi-profile`): np 4, 1 x 2 x 2 pencils, stock/x4/x16, start-up cancelled (long minus short);
- latency exposure from the O-004 injected runs (OpenFOAM 1.00, ours 1.04);
- $\Delta t$: OpenFOAM 0.2 (A-009), ours 0.2725 (mean adaptive step of `t017-z2-cfl10`, the scorecard value);
- the network is ASSUMED (`bench/eval/spec.json`: $\alpha$ 2 µs, $\alpha_\text{coll}$ 3 µs per stage, 12.5 GB/s per node, 48 ranks per
  node) and varied in the sensitivity table.

**Method:** `analyse.py` (copied here; it reads the O-004 records from `results/wt-t018/results/o004/`). Everything is PROJECTED.
- Halo bytes:
  - **ours, from the code**, not fitted: 22 field-planes per step. Each RK stage does `fillGhosts` (u, v, w with edges) and `project`
    (u, v, w, then $\phi$), plus one exchange of $\nu_\text{eff}$ per step; with one rank across periodic $x$ the $x$ faces go to
    the rank itself (counted by mpicount, never on a network). This reproduces the measured bytes (853/2121/5922 kB) and messages
    (50) exactly at all three sizes.
  - **OpenFOAM, fitted:** 1798 B per processor-face cell per step (one constant), within 1.6 % at all three sizes.
- Our all-to-alls: 12 per step, half on each sub-communicator, $8n(P-1)/P$ bytes each (calibrated factor 1.000).
- Process grids: ours x-pencils $1 \times p_y \times p_z$ with $p_y \le N_y = 50$ (as built), $p_y$ autotuned; OpenFOAM compact 3D
  blocks.
- The problem: stock boxes replicated in $x$ and $z$. Strong: $1.67\times10^4$ boxes (OpenFOAM $10^9$ cells, ours $2\times10^9$).
  Weak: 4 boxes per rank (= x16 on 4 ranks).

**Result:** `tables.md`. At the spec network, efficiency is relative to $10^3$ ranks:

| code | weak $10^5$ | strong $10^5$ | bound at scale | bytes per cell per step (weak, $10^3 \to 10^5$) | required MB/s per rank |
|---|---|---|---|---|---|
| pimpleFoam | 0.99 | 0.74 (0.64 if its reductions grow with $\log N$) | compute | 104 | 21 |
| ours, as built | 0.57 | 0.21 (0.25 with Bruck all-to-all) | network bandwidth | 127 → 268 | 276 → 583 |

- **Ours is bound by network bandwidth from $10^3$ ranks on.**
  - The spec network gives 260 MB/s per rank, but our solver needs 280–580 MB/s per rank before communication costs as much as compute.
  - The transposes move ~94 B per cell per step.
  - The halo of the x-pencils grows from 47 to 175 B per cell. The pencils span the whole $N_x$, which grows with the domain, while
    $N_y = 50$ caps $p_y$, so at $10^5$ ranks the cross-section is a few cells.
- **pimpleFoam stays compute-bound.** Its 5 µs per cell per step hides its 104 B per cell. At strong $10^5$ ranks its ~410
  reductions per step make latency comparable to compute.
- **What-if, ours on 3D blocks** (2 extra transposes per Poisson solve): the halo drops to 8–66 B per cell. Weak efficiency at $10^5$
  stays 0.58 because the transposes still dominate. Strong efficiency at $10^5$ goes from 0.21 to 0.34.
- **Sensitivity** (36 network combinations) at $10^5$ ranks, weak efficiency: ours 0.49–0.66, OpenFOAM 0.92–0.99.
- **The spec projection understates our traffic.** `bench/model/project.py`, i.e. score.py §4, gives ours a weak efficiency of 0.98
  at $10^5$, because its $n^{1/2}$ halo law and its laptop off-rank fraction of 1/2 understate our bytes about 4x. It also counts our
  $x$ self-messages as network traffic and projects strong scaling at equal cells, not for the same physical problem.

**Caveats:**
- c_cell comes from 4 ranks on the laptop (its memory-bandwidth share, its cache sizes).
- GAMG coarse-level agglomeration at scale is not modelled, which is optimistic for OpenFOAM.
- Bruck all-to-all needs uniform `MPI_Alltoall`. Our `Alltoallv` gets pairwise or linear algorithms in Open MPI.
- Overlap of communication and compute is not modelled. Both codes measured exposure ≈ 1.

**Addendum (2026-12-12, shortlist re-rank):** `levers.py` → `levers.txt`, using PR #30's `geometry.py` and spec.
- **Process-grid autotune:** the best $p_y$ saves 0–46 % against the better of the naive valid grids $p_y = 1$ and $p_y = N_y$
  ($10^3$–$10^4$ ranks).
- **Node-aware placement:** with the $y$ sub-communicator inside a node (rank order $y$-fastest, $p_y \le 48$), the $y$ halos and
  the $y$ all-to-alls leave the network. Saving 22–47 %. On-node copies are treated as free, so this is optimistic.
