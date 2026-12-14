# Performance model (T-019, ADR-0007)

Both models project the step time to $10^3$–$10^5$ ranks for a code benchmarked with `--mpicount`.
- **Measured:** the compute cost per cell and the per-step communication (messages, bytes, collectives, all-to-alls).
- **Assumed:** the network ($\alpha$, $\beta$, ranks per node), from `bench/eval/spec.json` until O-002.

Everything either model prints is PROJECTED.

| file | model | used when |
|---|---|---|
| `geometry.py` | Communication from the subdomain geometry. Halo bytes and messages come from the code's exchange plan (`planes`) or from a per-face constant fitted on the records (`per_face`). All-to-all partners and bytes come from the process grid, with $(P-1)/P$ off-rank. The process grid is autotuned within each code's limits (x-pencils: $p_y \le N_y$). Strong scaling solves the **same physical problem** for both codes. | spec `codes.<code>.geometry` is set and the manifest's `comm` records are labelled by size (score.py §4) |
| `project.py` | Power laws: halo bytes $\propto n^e$, all-to-all partners $\sqrt{p}$, $p-1$ or none; strong scaling at equal cells. | otherwise (fallback) |

**Why the geometry model exists.** The power-law model understated our solver's network bytes about 4x at $10^5$ ranks
([`docs/reports/scaling-model.md`](../../docs/reports/scaling-model.md) §7):
- our x-pencils span the whole $N_x$, so they get thin as the domain grows;
- the laptop's 2×2 grid has only 1/2 of each transpose off-rank;
- a rank that is its own periodic neighbour sends through MPI, which mpicount counts.

**Calibration check.** `score.py` prints the model against the measured bytes and messages at every calibration size. If a code's
exchange plan changes, that check shows it: update `geometry.halo` in the spec.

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
    **Not in `bench/eval/spec.json`** (A-064 D3; orch ruled 14 Dec: fold into v11b, and no spec `_note`, because any edit moves
    the canonical sha every card cites). So a spec-driven projection (`project.py`, `score.py`) still uses the v10 terms. The
    `structure` projections are the run records `o017-layout-projection-v11` and `o017-layout-projection-v11-1`: each carries the
    script that sets `structure` and its references, and reruns to a 0.0 difference. Two limits stand in the way of a plain copy
    into the spec. First, the model takes one `structure.reference` for both kinds (`project` → `best_grid` → `step` →
    `mg_structure` share one geometry), while v11 and v11.1 pass one per kind from the script (strong `{"mesh": [5120, 6144]}`,
    weak `{"block": [80, 96]}`); a spec entry needs a per-kind `reference` and the kind threaded through `best_grid` and `step`.
    Second, those fits and the 80 x 96 block belong to the 40 x 50 x 48 box and v7's calibration, while the spec's box is now
    60 x 50 x 48. v11b is to do both: the per-kind reference and the spec entry, calibrated on the headline mesh, in one protected
    PR with `SPEC-CHANGE:`.
- `network.bisection`: a bisection-limited all-to-all, with bytes $\times \max(1, (m/m_0)^e)$ for a communicator spanning $m$ nodes.

Every new parameter is ASSUMED. The formulas are in the `geometry.py` docstring, and the layout study is `docs/reports/layout-study.md`.

**Self-tests:** `python3 bench/model/geometry.py --self-test` and `python3 bench/model/project.py --self-test`.

**Next:** validate both models against cluster runs (O-002), then add overlap and topology if the cluster data asks for them.
