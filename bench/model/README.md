# Performance model (T-019, ADR-0007)

Both models project the step time to $10^3$–$10^5$ ranks for a code benchmarked with `--mpicount`.
- **Measured:** the compute cost per cell and the per-step communication (messages, bytes, collectives, all-to-alls).
- **Assumed:** the network ($\alpha$, $\beta$, ranks per node), from `bench/eval/spec.json` until O-002.

Everything either model prints is PROJECTED.

| file | model | used when |
|---|---|---|
| `geometry.py` | Communication from the subdomain geometry. Halo bytes and messages come from the code's exchange plan (`planes`) or from a per-face constant fitted on the records (`per_face`). All-to-all partners and bytes come from the process grid, with $(P-1)/P$ off-rank. The process grid is autotuned within each code's limits (x-pencils: $p_y \le N_y$). Strong scaling solves the **same physical problem** for both codes. | spec `codes.<code>.geometry` is set and the manifest's `comm` records are labelled by size (score.py §4) |
| `counterflow2d.py` | The flame case, our solver only: messages counted from the code, computing cost from records. Its tables and what follows from them: [`docs/reports/counterflow2d-projection.md`](../../docs/reports/counterflow2d-projection.md) | `counterflow2d.py`; not used by score.py |
| `project.py` | Power laws: halo bytes $\propto n^e$, all-to-all partners $\sqrt{p}$, $p-1$ or none; strong scaling at equal cells. | otherwise (fallback) |

**Why the geometry model exists.** The power-law model understated our solver's network bytes about 4x at $10^5$ ranks
([`docs/reports/scaling-model.md`](../../docs/reports/scaling-model.md) §7):
- our x-pencils span the whole $N_x$, so they get thin as the domain grows;
- the laptop's 2×2 grid has only 1/2 of each transpose off-rank;
- a rank that is its own periodic neighbour sends through MPI, which mpicount counts.

**Calibration check.** `score.py` prints the model against the measured bytes and messages at every calibration size. If a code's
exchange plan changes, that check shows it: update `geometry.halo` in the spec. Ours' plan (10 calls, 10 edge + 12 face
field-planes) is the step's own and is unchanged by v9's levers; `solver_comm_plan` pins it, and v11b counted it again on the
multigrid build (host6 job 021).

**Interface.** The formulas are in each module's docstring and in `docs/performance-methodology.md` §5 and §8.
- `geometry.calibrate(geom, entries, sizes, load)` then `geometry.project(cal, spec, code, x_lat)`;
- `project.calib_from_record(rec)` then `project.project(calibs, spec, code, x_lat)`.

**Layout options (O-017, 2026-12-12).** `codes.<code>.geometry` may also set the following. All are optional: without them the model
is unchanged, and scorecard v2 and its doubled-bandwidth card reproduce byte for byte.
- `decomp: "y-pencil"`: $p_x \times 1 \times p_z$, with sub-communicators `x` and `z`.
- `alltoall.calls_per_step`: explicit calls per sub-communicator.
- `node_local`: that sub-communicator stays inside a node when it is small enough. Its bytes are charged at `network.intra_node_Bps`
  and its latency at `network.alpha_intra_s`.
- `pressure: {"model": "mg", ...}`: a halo-only multigrid pressure solve, given as a cost factor over the direct solve, V-cycles,
  levels and reductions. Two optional keys describe `PoissonMG` as built (A-015). Absent, the earlier model is unchanged.
  - `reductions_per_cycle`: default 2; the build does 1.
  - `agglomeration: {"group": g, "coarse_ranks": c}`: per cycle, $\lceil \log(p/c) / \log g \rceil$ agglomerations, each a gather and a
    scatter of $\lceil\log_2 g\rceil\,\alpha_\text{p2p}$, plus the coarsest grid's all-gather over $\min(p, c)$ ranks.
  - `halo_msgs` (A-041, O-017 v10): the exchanges' messages per cycle and level, when they differ from the planes they carry. A
    2-deep exchange is one message of two planes. Latency counts `halo_msgs`, bytes count `halo_planes`. Absent, they are equal.
  - `structure` (A-055, O-017 v11): the multigrid's messages and bytes from `PoissonMG`'s real hierarchy, replicated in
    `mg_hierarchy` (x-z coarsening by 2 or 3, aniso 2, agglomeration), on the busiest rank's chain. It replaces the `levels`,
    `halo_*` and `agglomeration` terms. Keys: `msgs_per_level_neighbour` and `bytes_per_face_cell` (np 4 fits), `msgs_per_agg`
    (fitted on `a055-k0p-m2`), `box_len`, `share` (`node`: an agglomerated level's bytes weighted by max(1/ranks per node, active
    share); `raw`: unweighted), optional `fp64_shift_below` (A-054: levels charged x2 below that threshold), optional
    `k0: "global"` (pimpleFoam-style k0 for ours = measured Allreduce per step minus the solves' reductions; needs `a0` in the
    calibration), and `reference` (the integer mesh the hierarchy is evaluated on: `{"block": [bx, bz]}` on q x q ranks, or
    `{"mesh": [X, Z]}` tiled exactly; see `reference_tiling`). Absent, the v10 terms are unchanged. A-064 (batch D of the external
    re-audit): every reference tiling is one the solver accepts, i.e. its coarsest grid has at most `MG_COARSEST_MAX` (4096) x-z
    cells, as `PoissonMG` requires (`mg_coarsest_cells`). Weak: round($\sqrt p$) unless that mesh is refused, else the nearest legal
    $q$ in $|\log(q^2/p)|$ (174, 315, 549 at $3\cdot10^4$, $10^5$, $3\cdot10^5$); strong: a refused mesh raises `ValueError`. The
    coarsest level's prolongation ghost exchange is counted too (one message per neighbour per cycle where the coarsest grid is
    spread over ranks, FP32 bytes, x2 for an FP64 level; `coarsest_ghost_msgs`, `coarsest_ghost_bytes`).
    **In `bench/eval/spec.json` since v11b** (A-072, D3; protected PR, `SPEC-CHANGE:`). `reference` may hold one entry per kind,
    `{"strong": {"mesh": [X, Z]}, "weak": {"block": [bx, bz]}}`; `project` hands each kind a geometry with its own (`for_kind`),
    which is what the v11 and v11.1 scripts did by hand (self-test 21). The spec's values are v11b's, for the 60 x 50 x 48 box:
    strong 7680 x 6144 (128 x 128 boxes), weak 120 x 96 (2 x 2 boxes per rank), and the constants refitted on host6 job 021's
    counts (D1 x16 on 2x2/4x4/8x8, v9's code; multigrid = Isend minus the step's plan, over 6 cycles, as v11.1): 5.8643 / 3.2857 /
    23.074. v11's 5.89 / 4.0 / 25.5 came from v7's code on 40 x 50 x 48. The multigrid's one inter-cycle exchange per solve (FP32,
    finest level; only when a second cycle runs) is inside these per-cycle constants, as in v11. **Bytes since v11b.1** (A-072,
    `a072-mg-bytes-residual-desk`): a z exchange sends whole planes, the level's 2G x ghost columns included (`ghost_depth` G, default 1;
    2 with `mg_ca_smooth`), and a level directly above an agglomeration makes one more exchange per cycle, charged
    (`MG_EXCHANGES_PER_LEVEL` + 1) / `MG_EXCHANGES_PER_LEVEL` = 7/6 of its bytes. v11b's form (z faces without the ghost columns, every
    level alike; constant 24.641) left the busiest rank's bytes 0.974 / 1.040 / 1.136 of the measured at np 4 / 16 / 64; with the two
    terms and the bytes constant refitted (23.074) they are 0.997 / 1.003 / 1.011 (self-test 22). The messages are unchanged.
    `k0: "global"` needs `a0`, the all-reduces per step. `calibrate` takes them from a long/short pair or, since A-072, from a
    single record's mpicount `functions` (Allreduce calls / steps, as run_scaling's `per_step`). A record without them is refused,
    so a scorecard's projection needs mpicount records. The v11 and v11.1 projections (`o017-layout-projection-v11`, `-v11-1`)
    set `structure` from their scripts and still rerun to a 0.0 difference.
- `network.bisection`: a bisection-limited all-to-all, with bytes $\times \max(1, (m/m_0)^e)$ for a communicator spanning $m$ nodes.

Every new parameter is ASSUMED. The formulas are in the `geometry.py` docstring, and the layout study is `docs/reports/layout-study.md`.

**Self-tests:** `python3 bench/model/geometry.py --self-test`, `python3 bench/model/project.py --self-test` and `python3 bench/model/counterflow2d.py --self-test`.

**Next:** validate both models against cluster runs (O-002), then add overlap and topology if the cluster data asks for them.
