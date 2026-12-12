# Scaling model: both codes projected to $10^3$–$10^5$ ranks (T-019, 2026-12-12)

> **Everything here is PROJECTED, and the network is ASSUMED.**
> - The inputs are measured on one laptop (4 ranks).
> - The network numbers are generic InfiniBand-class values from `bench/eval/spec.json`, not the IISc cluster's (O-002).
> - The scorecard says NOT CLAIMABLE, so no speedup is stated (ADR-0007, CLAUDE.md rule 5).
>
> Run record: `t019-projection` (script, tables and figure script inside).

## 1. Summary
1. **pimpleFoam stays compute-bound at scale.**
   - It spends about 5 µs of compute per cell per step, which hides its ~100 bytes of halo traffic per cell.
   - Weak scaling holds (efficiency 0.99 at $10^5$ ranks over $10^3$).
   - In strong scaling its ~410 reductions per step become as costly as compute at $10^5$ ranks ($10^4$ cells per rank): efficiency
     0.74, or 0.64 if its reduction count keeps growing with problem size.
2. **Our solver, as built, is bound by network bandwidth from $10^3$ ranks on.**
   - It computes a cell-step in 0.46 µs (pimpleFoam: 5.1 µs) but sends 130–270 bytes per cell per step: about 90 B in the
     pressure-solve transposes, the rest in halos.
   - To keep communication below compute it needs 280–580 MB/s per rank. The assumed network gives 260.
   - Weak-scaling efficiency at $10^5$ ranks is 0.57 (0.49–0.66 over the network range). Strong scaling to $2\times10^4$ cells per
     rank reaches 0.21.
3. **Our x-pencils get thin.**
   - Each pencil spans the whole $x$ length, which grows with the domain, while $N_y = 50$ caps the ranks across $y$.
   - At $10^5$ ranks a pencil's cross-section is a few cells, and the halo per cell grows 4x (§4).
   - Putting the explicit part on 3D blocks fixes the halo. It does not fix the transposes, so weak efficiency stays 0.58.
4. **The projection that `score.py` prints is too optimistic for our solver.** It shows weak efficiency 0.98, because:
   - its halo law ($n^{1/2}$) and its laptop off-rank fraction understate our bytes about 4x at $10^5$ ranks;
   - it counts our self-messages as network traffic;
   - it projects strong scaling at equal cell counts, not for the same physical problem.
   A protected follow-up PR brings this model into `bench/model` and `score.py` (§7).
5. **What this means for Phase 2.**
   - Communication volume, not latency or reductions, is what our design must cut at the target. The ranked candidates are in §8.
   - The model's inputs that only the cluster can give are listed in §9.

![Projected share of the step time by resource, both codes, weak and strong scaling](figures/scaling-model-split.png)

## 2. Measured versus assumed
| Input | Value | Source |
|---|---|---|
| Compute per cell per step, $c_\text{cell}$ | OpenFOAM 2.8–5.1 µs, ours 0.31–0.46 µs (cache to DRAM regime) | **measured**, 4 laptop ranks, O-004 records |
| Halo bytes and messages per step | ours from the code, exact; OpenFOAM 1798 B per processor-face cell, within 1.6 % | **measured** (mpicount, `o004-mpi-profile`) |
| All-to-alls per step | ours 12 (4 transposes x 3 RK stages), $8n$ bytes each at scale | **measured** |
| Reductions per step | OpenFOAM 387 / 406 / 414 at 0.06 / 0.24 / 0.96 M cells; ours 4 | **measured** |
| Latency exposure | OpenFOAM 1.00, ours 1.04 (no overlap) | **measured** (20 µs injected) |
| $\Delta t$ | OpenFOAM 0.2 (A-009), ours 0.2725 (mean adaptive step, `t017-z2-cfl10`) | **measured** |
| $\alpha$ per message, $\alpha_\text{coll}$ per reduction stage | 2 µs, 3 µs | **ASSUMED** (spec) |
| Node injection bandwidth, ranks per node | 12.5 GB/s, 48 (= 260 MB/s per rank) | **ASSUMED** (spec) |
| Process grids at scale | ours $1 \times p_y \times p_z$, $p_y \le 50$, autotuned; OpenFOAM compact 3D blocks | **modelled** |

## 3. The model
**The problem.** Both codes solve the same physical problem: stock boxes ($4\delta \times 2\delta \times 2\delta$) replicated in $x$
and $z$, the ADR-0007 size family. Each code uses the mesh its accuracy evidence uses (ADR-0005): OpenFOAM 40×50×30 per box, ours
40×50×60. So for the same physical problem our solver has twice the cells.
- **Strong:** $1.67\times10^4$ boxes (OpenFOAM $10^9$ cells, ours $2\times10^9$).
- **Weak:** 4 boxes per rank, which is the ×16 size on 4 ranks, as measured.

**Time per step on $p$ ranks** with $n = N/p$ cells per rank:

$$
T = c_\text{cell}\,n \;+\; x_\text{lat}\Big(m\,\alpha + k_0\,\alpha_\text{coll}\lceil\log_2 p\rceil + \sum_\text{a2a} L(P)\Big)
\;+\; \beta_\text{rank}\Big(B_\text{halo} + \sum_\text{a2a} 8 n \tfrac{P-1}{P}\Big),
\qquad \beta_\text{rank} = \frac{\text{ranks per node}}{\text{node bandwidth}}
$$

- **Compute:** $c_\text{cell}$ comes from the measured size whose cells per rank is closest to $n$. This is the spec rule, and it
  carries the laptop's cache effects.
- **Our halo, from the code:** each RK stage exchanges $u, v, w$ with edges (`fillGhosts`), then $u, v, w$ and $\phi$ faces
  (`project`); $\nu_\text{eff}$ is exchanged once per step. That is 22 field-planes per step, and the model takes the exact plane
  sizes of the subdomain.
  - With one rank across periodic $x$, the $x$ planes go to the rank itself. mpicount counts them; the network never sees them.
  - This reproduces the measured bytes (853 / 2121 / 5922 kB) and messages (50 per step) exactly at all three sizes.
- **OpenFOAM's halo:** 1798 B per processor-face cell per step, which is one constant across the three sizes, within 1.6 %. It sends
  701 messages per neighbour per step.
- **Our all-to-alls:** 12 per step, half on the $z$ and half on the $y$ sub-communicator ($P = p_z$ or $p_y$ partners).
  - Pairwise algorithm: $L(P) = (P-1)\alpha$.
  - A Bruck variant, $L = \lceil\log_2 P\rceil\alpha$ for twice the bytes, is shown separately. It needs uniform `MPI_Alltoall`:
    Open MPI runs our `Alltoallv` pairwise or linear.
- **Process grids:**
  - ours: $p_y$ is autotuned per point (`run.dims`), within the code's limits $p_y \le N_y$ and $p_z \le \min(N_x, N_z)$;
  - OpenFOAM: the best compact 3D block grid.
- **Not modelled:**
  - overlap (both codes measured none);
  - GAMG's coarse-level agglomeration at scale, which is optimistic for OpenFOAM;
  - network contention beyond injection bandwidth;
  - the node's memory bandwidth per core, for which $c_\text{cell}$ is the laptop's.

## 4. Results at the assumed network
Efficiency is relative to $10^3$ ranks.

| code | kind | $p$ | cells per rank | grid $p_x \times p_y \times p_z$ | halo cells / $n$ | $T_\text{step}$ | compute / latency / bytes | efficiency |
|---|---|---|---|---|---|---|---|---|
| pimpleFoam | weak | $10^3$ | $2.4\times10^5$ | 34×1×29 | 0.06 | 1.33 s | 91 / 1 / 7 % | 1.00 |
| pimpleFoam | weak | $10^5$ | $2.4\times10^5$ | 340×1×294 | 0.06 | 1.34 s | 91 / 2 / 7 % | 0.99 |
| pimpleFoam | strong | $10^3$ | $10^6$ | 38×1×26 | 0.03 | 5.27 s | 96 / 0 / 4 % | 1.00 |
| pimpleFoam | strong | $10^4$ | $10^5$ | 110×1×91 | 0.09 | 483 ms | 82 / 5 / 13 % | 1.09 |
| pimpleFoam | strong | $10^5$ | $10^4$ | 259×2×193 | 0.24 | 71 ms | 39 / 38 / 23 % | 0.74 |
| ours | weak | $10^3$ | $4.8\times10^5$ | 1×3×333 | 0.26 | 458 ms | 48 / 1 / 51 % | 1.00 |
| ours | weak | $10^4$ | $4.8\times10^5$ | 1×7×1429 | 0.48 | 567 ms | 39 / 3 / 58 % | 0.81 |
| ours | weak | $10^5$ | $4.8\times10^5$ | 1×14×7143 | 0.90 | 802 ms | 27 / 11 / 62 % | 0.57 |
| ours | strong | $10^3$ | $2\times10^6$ | 1×1×1000 | 0.26 | 1.65 s | 55 / 1 / 44 % | 1.00 |
| ours | strong | $10^4$ | $2\times10^5$ | 1×9×1111 | 0.61 | 252 ms | 32 / 6 / 63 % | 0.65 |
| ours | strong | $10^5$ | $2\times10^4$ | 1×50×2000 | 2.48 | 79 ms | 8 / 33 / 59 % | 0.21 |

- **pimpleFoam's strong efficiency above 1** (1.09 at $10^4$) is the laptop cache effect in $c_\text{cell}$: 4.0 µs per cell at
  $10^5$ cells per rank against 5.1 µs at $10^6$.
- **If pimpleFoam's reductions keep growing** as $279 + 6.9\log_2 N$ (fitted to the three sizes; 485 at $10^9$ cells), and its
  neighbours double with irregular (scotch) subdomains, strong efficiency at $10^5$ falls to 0.64 and latency dominates.
- **Bruck all-to-alls** help ours only in the strong limit: 66 ms and efficiency 0.25 at $10^5$.
- **The halo growth is geometric.**
  - Weak scaling grows the domain, so each x-pencil gets longer ($N_x$ from 2500 to 25000 cells) and thinner.
  - $p_y \le 50$ forces most of the ranks into $z$.
  - Halo cells per cell owned rise from 0.26 to 0.90 (weak) and to 2.5 (strong, $10^5$).

## 5. Network balance (independent of the assumed network)
Bytes each rank sends per step, divided by its compute time per step, gives the injection bandwidth per rank at which communication
takes as long as computing. With no overlap, a network below this line makes the code bandwidth-bound.

| code | kind | $p$ | bytes per cell per step (halo + all-to-all) | compute per cell | needs per rank |
|---|---|---|---|---|---|
| pimpleFoam | weak | $10^3$–$10^5$ | 104 + 0 | 5.1 µs | 21 MB/s |
| pimpleFoam | strong | $10^3$ / $10^4$ / $10^5$ | 51 / 161 / 432 | 5.1 / 4.0 / 2.8 µs | 10 / 40 / 156 MB/s |
| ours | weak | $10^3$ / $10^4$ / $10^5$ | 47+80 / 89+89 / 175+93 | 0.46 µs | 276 / 390 / 583 MB/s |
| ours | strong | $10^3$ / $10^4$ / $10^5$ | 46+48 / 115+91 / 519+95 | 0.46 / 0.40 / 0.31 µs | 206 / 513 / 1981 MB/s |
| ours on 3D blocks (what-if) | weak | $10^3$ / $10^4$ / $10^5$ | 8+93 / 12+119 / 66+138 | 0.46 µs | 221 / 287 / 446 MB/s |

**For scale:** the assumed network gives 260 MB/s per rank (12.5 GB/s, 48 ranks per node). A 25 GB/s node with 128 ranks gives 195.

**How to read this.** Because our solver's compute per cell is cheap, the network now sets its speed. This is the usual fate of
FFT-based solvers at scale. The useful levers are therefore bytes per cell, and overlapping those bytes with
compute.

## 6. Sensitivity and bias
**Range of the result.** We varied $\alpha$ (1, 2, 5 µs), $\alpha_\text{coll}$ (3, 10, 30 µs per stage), node bandwidth (12.5, 25 GB/s)
and ranks per node (48, 128), 36 combinations in all. Efficiency at $10^5$ ranks:

| code | weak | strong |
|---|---|---|
| pimpleFoam | 0.94–0.99 (0.92–0.99 with growing reductions) | 0.20–0.87 (0.16–0.76) |
| ours, x-pencils | 0.49–0.66 | 0.14–0.30 (0.17–0.36 with Bruck) |
| ours, 3D blocks (what-if) | 0.49–0.68 | 0.24–0.47 |

**Direction of each simplification:**

| simplification | favours |
|---|---|
| GAMG coarse levels not modelled; reduction count only extrapolated | OpenFOAM |
| pairwise $(P-1)\alpha$ all-to-all latency. Real MPI posts all messages at once, and for small messages libraries switch to Bruck-type $\lceil\log_2 P\rceil$ algorithms, so this is conservative for ours (orch's review of #30) | OpenFOAM |
| no overlap of communication and compute (both measured ≈ 1 exposure; ours could overlap the transposes) | OpenFOAM |
| full-bisection network, no contention | ours (all-to-all traffic is the most contention-sensitive) |
| $c_\text{cell}$ from 4 laptop ranks; a server core gets less memory bandwidth | neither clearly: both codes are memory-bound |
| Re$_\tau$ = 395 replicated: $N_y$ stays 50 at any size | OpenFOAM (a higher-Re problem has a large $N_y$ and fatter pencils) |

## 7. What changes in `bench/model` and `score.py`
These are protected files, so the changes come in a separate PR that needs the other agent's approval. Every item makes our
projection less favourable to us:
1. **Strong scaling of the same physical problem.** Each code gets the cells its validated mesh needs. Today both get $10^9$, which
   gives our solver half the domain.
2. **Halo from the subdomain geometry**, in place of the $n^e$ law: our code's exact exchange plan; OpenFOAM's per-face constant. Self
   messages stay off the network.
3. **All-to-all partners and bytes from the process grid**, with $p_y \le N_y$, and the off-rank fraction $(P-1)/P$ in place of the
   laptop's 1/2.
4. **$\Delta t$ from the manifest before the record**, as the perf gate already does. The O-004 records come from short laminar starts,
   with mean steps of 0.31–0.37 in place of 0.2725.

## 8. Implications for our design (Phase 2 candidates)
**Where the time goes.** At the target ($10^4$ ranks, spec network), our step splits as follows:

| | compute | halo bytes | all-to-all bytes | latency |
|---|---|---|---|---|
| weak | 39 % | 29 % | 29 % | 3 % |
| strong | 32 % | 35 % | 28 % | 6 % |

The shortlist's gains $G$ should use these fractions, not the laptop's. In order of projected effect:

| technique | what it cuts | projected effect at $10^4$ ranks |
|---|---|---|
| [pressure-once-per-rk-step](../../kb/techniques/pressure-once-per-rk-step.md) | 2 of 3 Poisson solves: 8 of 12 all-to-alls, 8 of 22 halo field-planes, 2/3 of the Poisson compute | ~30 % of the step, before the compute part; accuracy risk |
| [reduced-precision-transpose](../../kb/techniques/reduced-precision-transpose.md) | half the all-to-all bytes | 14 % |
| halo audit: exchange only what each stencil reads; fuse the `project` exchanges into `fillGhosts` | some of the 22 field-planes per step | 1.3 % (weak) to 1.6 % (strong) per field-plane removed; how many can go is not yet known |
| [overlap-transpose-fft](../../kb/techniques/overlap-transpose-fft.md) | hides transpose time behind FFT and tridiagonal work | up to min(compute, comm) |
| 3D blocks for the explicit part (what-if above) | halo of thin pencils | 7 % |
| [node-aware-alltoall](../../kb/techniques/node-aware-alltoall.md) | message count | small in the bandwidth regime; for strong scaling past $10^4$ |
| [process-grid-autotune](../../kb/techniques/process-grid-autotune.md) | already assumed here (`run.dims`) | required: MPI's default grid is invalid at scale ($p_y > N_y$) |

**A trap to note.** The default grid from `MPI_Dims_create` is near-square (400 × 250 at $10^5$ ranks), so $p_y > N_y = 50$, which our
solver rejects. Runs at scale must set `run.dims`.

## 9. What we need from the cluster (O-002)
1. **One full node:** $c_\text{cell}$ for both codes with every core busy (the memory bandwidth per core at the target), at the ×4 and
   ×16 sizes. Plus STREAM triad.
2. **Network:**
   - ping-pong latency and bandwidth (OSU `osu_latency`, `osu_bw`);
   - `MPI_Allreduce` time for 8 bytes against $p$ (`osu_allreduce`);
   - `MPI_Alltoall(v)` time against $P$ and message size (`osu_alltoall`), on 2–64 nodes;
   - node injection bandwidth under all-to-all load (`osu_mbw_mr`).
3. **The fabric:** ranks per node, NIC rate, and topology (fat tree or dragonfly, taper).
4. **Validation runs:**
   - both codes with `--mpicount` on 1, 2, 4, 8, 16 nodes, weak (4 boxes per rank) and strong;
   - check this model point by point, then refit $\alpha$, $\beta$ and $c_\text{cell}$;
   - include the reduction count of pimpleFoam at $\ge 10^7$ cells, to settle the growth question in §4.
5. **Pinning and process-grid behaviour:** `--map-by core` versus by socket; `run.dims` sweeps (A-003).

## 10. Reproduce
1. `collab.py run show t019-projection` contains `analyse.py`, `tables.md` (every number above), `projection.json` and `fig.py`.
2. The inputs are the 16 O-004 records (`o004-mpi-profile`).
3. Run `python3 analyse.py`, then `python3 fig.py`. The paths at the top of each script point to the record locations on the
   machine that ran them.
