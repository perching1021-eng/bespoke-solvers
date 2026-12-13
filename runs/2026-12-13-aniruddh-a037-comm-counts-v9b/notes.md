# A-037: ours' communication at scale on the v7 mesh, per step, before and after synchronous candidate techniques

PROJECTED structure, network ASSUMED (O-002 open). Laptop: analysis scripts only, no solver runs.

**Question.** At $p = 3\cdot10^5$–$10^6$ (v9's strong and weak points), what does ours send and wait on per rank per step? How
many messages, synchronisations and bytes does each synchronous candidate remove? Counts, not times: no α/β enters the
ranking (orch 2026-12-13 12:28 and 12:32 UTC). Asynchronous techniques are parked (Aniruddh 2026-12-13).

**Inputs**
- The registered projection v9 (`o017-layout-projection-v9`, its `v9proj.py`, pinned model `results/wt-model` 20bd4ce).
- The code structure:
  - `solvers/channel395/src/core/poisson_mg.{hpp,cpp}`: 8 exchanges per level per V(2,1) cycle, 7 when $\phi$ starts at 0 (A-023), x then z (corners), 4 messages each; agglomeration gathers and scatters, and one coarsest all-gather;
  - `case/channel.cpp` and `case/main.cpp`: 7 global all-reduces per step, namely 1 CFL max, 3 bulk sums (one per stage) and 3 multigrid mean shifts (one per solve, fixed cycles).
- mpicount on the v7 mesh, lab-2 job 354 (`o017-v9-calib-lab-12900k-2`).

**Scripts** (repo root)
- `python3 results/scout-comm/breakdown.py <v9 record dir>` → `breakdown.json`. Splits v9's network terms into momentum and multigrid, bytes and messages, at every v9 point. The split re-sums to v9's `t_lat` and `t_bw` at every point ("ok").
- `python3 results/scout-comm/audit.py` → `audit.json`. Model against measured mpicount on the job-354 blocks:
  - model bytes are 1.05–1.16× measured;
  - model messages are 1.11–1.52× measured (A-023's skip and 2-rank axes);
  - collectives measured 19.3–25.3 per step at 4 ranks.
- `python3 results/scout-comm/counts.py` → `counts.json`. Per technique and point:
  - messages and network-crossing messages;
  - neighbour rounds, group collectives (agglomeration) and global collectives;
  - network MB.
  It uses v9's levels and bytes at each point.

**Baseline per rank per step** (`counts.json`). "Path rounds" are the critical-path synchronisation rounds per step:
- neighbour rounds;
- plus $\log_2(\text{group})$ per agglomeration gather or scatter, and $\lceil\log_2 25\rceil$ per coarsest all-gather;
- plus $\lceil\log_2 p\rceil$ per global all-reduce.

They are counts, with no α or β.

| point | cells/rank | levels | messages | neighbour rounds | group coll. | global coll. | path rounds | network MB |
|---|---|---|---|---|---|---|---|---|
| strong 3e5 | 5 333 | 12 | 2 344 | 1 172 | 90 | 7 | 1 503 | 1.44 |
| strong 1e6 | 1 600 | 11 | 2 152 | 1 076 | 102 | 7 | 1 438 | 0.80 |
| weak 3e5 | 384 000 | 14 | 2 728 | 1 364 | 90 | 7 | 1 695 | 12.1 |
| weak 1e6 | 384 000 | 14 | 2 728 | 1 364 | 102 | 7 | 1 726 | 12.1 |

Multigrid halos are 98 % of the messages. Momentum halos are 40 messages per step, 1.5–1.9 %.

**Removed at 3e5–1e6** (range over the four points)

| technique | messages | network msgs | path rounds | group coll. (calls) | global coll. | network bytes |
|---|---|---|---|---|---|---|
| CA smoothing, 2-deep ghosts + interpolation into ghosts | −49 % | −49 % | −37 to −40 % | 0 | 7 → 7 | −10 % |
| warm-started $\phi$, 1 V-cycle per solve | −49 % | −49 % | −44 to −45 % | −50 % | 7 → 7 | −36 to −37 % |
| node-aware x-z placement (6×8 ranks per node) | 0 | −71 % (v9: −85 %) | 0 (most become intra-node) | 0 | 7 → 7 | −71 % (v9: −85 %) |
| agglomeration 4×4 per step instead of 2×2 | 0 | 0 | 0 to +2 % (the tree depth does not shrink) | −40 to −47 % | 7 → 7 | 0 |
| fused reductions (mean shift into the bulk sum, CFL into stage 3) | 0 | 0 | −4 to −6 % | 0 | 7 → 3 | 0 |
| x and z exchanges posted together (no corners read) | 0 | 0 | −32 to −35 % | 0 | 7 → 7 | 0 |
| 16-bit multigrid halo payloads | 0 | 0 | 0 | 0 | 7 → 7 | −33 % |
| overlap of halos with interior lines | 0 | 0 | 0 | 0 | 7 → 7 | 0 (hides exposure only) |
| pressure once per step (existing option, rejected at v7's CFL, O-016) | −65 to −66 % | −65 to −66 % | −65 % | −67 % | 7 → 3 | −48 to −49 % |
| stack, exact (no numerics change): CA + node-aware + fused + agg-16 | −49 % | −85 to −86 % (v9: −93 %) | −42 to −44 % | −40 to −47 % | 7 → 3 | −74 % (v9: −87 %) |
| stack + warm-1cycle | −74 % | −92 to −93 % (v9: −96 %) | −68 to −69 % | −70 to −74 % | 7 → 3 | −83 % (v9: −91 to −92 %) |

**Caveats**
- The counts follow the model's level formula, which gives 11–14 levels. The code's own counts are 1.1–1.5× lower (`audit.json`). Fractions removed hold either way: every technique acts per exchange or per cycle.
- Agglomeration steps use v9's rule, $\lceil\log_4(p/25)\rceil$. The code agglomerates by divisibility, so the real count can differ.
- The node-aware fraction assumes 48 ranks per node as a 6×8 x-z block (the ASSUMED network's ranks per node) and an MPI that keeps our mapping (we would build it ourselves, not rely on `reorder`).
- The CA count assumes 2-deep ghosts on every level. On levels whose local box is narrower than 2 cells it needs second-neighbour data or falls back to 1 exchange per sweep.
- The warm-start row is valid only if one warm cycle meets the accuracy gates. ADR-0009 found that one cold cycle shifts the statistics.

## v9b (2026-12-13 13:25 UTC): network shares against MPI's default placement
Orch (13:12 UTC) asked to state the node size next to the node-aware number. Doing that showed that v9's network columns were
against the wrong baseline. `base()` set `net_frac = 1`, i.e. every neighbour message crosses the network, which is the count for
one rank per node.

Ours creates its communicator with `MPI_Cart_create(reorder = 0)` (`core/decomp.cpp`), so ranks are row-major with $z$ fastest. With
$p_z \ge 48$ (true at $3\cdot10^5$–$10^6$), a 48-rank node holds a $1\times48$ strip in $z$: its $x$ faces ($2\cdot48$) and the strip's
two $z$ ends cross the network, **98 of 192 messages per exchange (0.510)**.

`counts.py` v9b:
- uses that default as the baseline (`NODE = 48`, ASSUMED until O-002, like $\alpha/\beta$);
- keeps node-aware at $28/192$ (0.146);
- assumes bytes cross at the message fraction (equal faces).

What changes: only the network columns of node-aware and of the stacks (the table above shows v9's values in brackets). Every other
column and row is a per-rank count and is unchanged. `counts-v9.json` keeps v9's output.

| | network messages removed | network bytes removed |
|---|---|---|
| node-aware $6\times8$ | −71 % | −71 % |
| stack, exact | −85 to −86 % | −74 % |
| stack + warm | −92 to −93 % | −83 % |

Other node sizes (node-aware vs default, per exchange): 16 ranks −53 %, 64 −75 %, 128 −81 %.
