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
`run.dims` (manual) in `src/case/main.cpp`; default `MPI_Dims_create`.

## References
- cuDecomp documentation, "Autotuning", https://nvidia.github.io/cuDecomp/autotuning.html
- N. Li, S. Laizet, "2DECOMP&FFT – a highly scalable 2D decomposition library and FFT interface", Cray User Group (2010).
