# Choose the process grid (and communication backend) by measurement at start-up

- **Category:** 5
- **Kind:** technique
- **Evidence level:** claimed (library docs)
- **Novelty:** established (2DECOMP&FFT's `p_row = p_col = 0` auto mode; cuDecomp's runtime autotuner)
- **Status:** idea
- **Predicted gain for channel395:** transposes and halos. The best $P_y \times P_z$ split depends on the mesh ($n_y = 50$ vs $n_z = 30$ here), the rank count and the network.
  Today `run.dims` defaults to `MPI_Dims_create`, which ignores the mesh shape. The gain is unknown until measured, likely 0–20 % of a step at fixed rank count. It is
  the cheapest experiment in this family, since `run.dims` already exists.

## Idea
At start-up (or once per machine and size, cached), time a few steps, or just the transposes and halos, for each factorisation $P = P_y P_z$, and pick the fastest.
cuDecomp also autotunes the communication backend (MPI vs NCCL and others) for transposes and halos separately, with transposes driving the grid choice by default.

## When it applies (preconditions)
Several valid process grids exist (any composite $P$), and the time per step is sensitive to their shape. Cost: a few warm-up steps per candidate.

## Expected gain and why
Matching the grid to the mesh balances the message sizes of the two transposes and the halo surface. Pencils with uneven extents can also cause load imbalance
(watch `max/mean` of the timers in `run.json`).

**At the target (PROJECTED, network ASSUMED; A-003, PR #40).** Strong problem: $10^9$ OpenFOAM cells, i.e. 7740×76×11610 with 60×76×90 per
box.
- `MPI_Dims_create`'s grid is **invalid from $10^4$ ranks**: $p_y > N_y = 76$ leaves ranks without cells.
- At $10^3$–4096 ranks, MPI's grid costs about 3× the modelled communication time of `run.dims=auto`. The model prefers a small $p_y$, so
  the $z \leftrightarrow y$ transpose stays inside fewer ranks.
- Reproduce with `solvers/channel395/tools/procgrid_projection.py`, which mirrors the solver's model, and its `--check` against the solver's log.
- **The model is pessimistic on latency:** it charges an all-to-all $(P-1)\alpha$, the pairwise algorithm. MPI libraries use
  $\sim\log_2 P$-round algorithms (Bruck) for small messages, so the latency term overstates large sub-communicators, and more so the
  larger one.
- The model's constants (halo plan, 12 all-to-alls per step, α, β) equal the solver's measured traffic and `bench/eval/spec.json`.
  `tests/comm_plan_test.py` checks this (PR #44).

**On one node (measured, a sanity check only; record `a003-sweep-lab-12900k`).** Lab desktop, 60×76×90 per box at stock and x4, np 4/8
(P-cores) and 16 (P+E), every factorisation plus `auto` and `mpi`, 5 repeats each:
- Sensible grids differ by at most about 5 %, which is the machine's noise floor (thermald holds ~95 °C; the same grid in two series
  differed by 5.6 %).
- Many $y$ splits ($p_y = 8$ or 16) are 11–16 % slower.
- `auto` is within 0.3–8.3 % of the best grid and never the worst; `mpi` is within 0.2–5.6 %.
- The transposes take 11–17 % of a step at 4 ranks, 14–19 % at 8 and 19–28 % at 16, even on shared memory. That share is what the
  projection says grows at scale.
- One node cannot show the target gain, whose α and β are a cluster network's (CLAUDE.md rule 10). The sweep only shows that `auto` is
  safe where the model doesn't apply.

## Costs and risks
Low effort. Results become machine-dependent (the chosen grid must be recorded: it already is, in `run.json` `process_grid`). Bitwise results depend on the layout,
so fix the grid when comparing runs.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| cuDecomp | docs (autotuning) | grid + backend, transpose-driven by default |
| 2DECOMP&FFT | not read | `decomp_2d_init(..., 0, 0)` auto grid |

## How to measure it in our code
Sweep `--set run.dims=PY,PZ` over all factorisations at 4 ranks (laptop) and later 16–64 (cluster); `time_per_step_s` and timers from `run.json` via
`bench/run_scaling.py --parser runjson`.

## Used in our solvers
`run.dims` in `src/case/main.cpp`. The default is **`auto`** since PR #40 (A-003): `core::rankGrids` in `src/core/procgrid.{hpp,cpp}`
returns every valid factorisation, cheapest by the model first. `mpi` (`MPI_Dims_create`) and an explicit `PY,PZ` remain.
- `run.json` records `process_grid`, `process_grid_mode`, `grid_model_s` and `grid_model_mpi_default_s`.
- α and β are runtime config: `run.grid_alpha_s` and `run.grid_beta_s_per_byte`.
- The scorecard timing series passes `run.dims` explicitly (`bench/perf_channel395.sh` `DIMS`) and used `mpi` on the lab desktop, so
  no scorecard number depends on the model.

## References
- cuDecomp documentation, "Autotuning", https://nvidia.github.io/cuDecomp/autotuning.html
- N. Li, S. Laizet, "2DECOMP&FFT – a highly scalable 2D decomposition library and FFT interface", Cray User Group (2010).
