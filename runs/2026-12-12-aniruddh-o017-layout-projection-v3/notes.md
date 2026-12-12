## Question
O-017 / A-012: with the **measured** multigrid parameters from A-012 instead of the ASSUMED $F$ = 4–14, does the halo-only multigrid
layout project asymptotically at or above pimpleFoam on the scorecard mesh? **It supersedes the multigrid rows of
`o017-layout-projection-v2`**, which assumed $F$ and O-016+.

## What changed against v2
- New rows "multigrid measured" (and "+1 cycle per decade of $p$") from `mg_measured.json`:
  - $F$ = 0.854: the MG / FFT `poisson_solve` time at np 5, tol $10^{-1}$, guess zero (record `a012-mg-round3-m60x76x90-lab-12900k-2`). The
    loaded-node value is used; np 1 gives 0.786.
  - Share of the solve in a step $\phi$ = 0.275 (FFT, np 1, same record), 1.00 V(2,1) cycle per solve, 8 halo planes per cycle per level,
    3 solves per step.
- O-016 is not adopted, so the cut sets are "no cuts" and "O-015" (no O-016+).
- Script `layouts.py` (in this record) on `bench/model/geometry.py` at main e441de9 (#52), the scorecard v2 calibration, via
  `results/o016proj/project_options.py`. Networks: the spec's injection model and a bisection-limited all-to-all ($m_0$ = 128 nodes, exponent 1/3).
  Every network parameter is ASSUMED.

## Result (PROJECTED; network ASSUMED)
Full tables: `layouts.md`, `layouts.json`, `layouts.out`. Cost ratio pimpleFoam ÷ ours, 60x76x90, no cuts, injection network:

| layout | weak $10^3$ / $10^5$ / $10^6$ | strong $10^3$ / $10^4$ / $10^5$ / $10^6$ |
|---|---|---|
| x-pencil as built | 0.70 / 0.45 / 0.28 | 0.77 / 0.44 / 0.31 / n/a |
| y-pencil, x-comm node-local | 0.90 / 0.83 / 0.56 | 0.86 / 0.74 / 0.57 / n/a |
| **multigrid measured** | **1.37 / 1.38 / 1.38** | **1.37 / 1.13 / 1.39 / 2.75** |
| multigrid measured, +1 cycle per decade | 1.37 / 1.20 / 1.13 | 1.37 / 1.00 / 0.82 / 0.96 |
| multigrid $F$ = 4 (ASSUMED, v2 style) | 0.70 flat | 0.71 / 0.57 / 0.65 / 1.13 |

- The multigrid rows are the same under the bisection-limited network (no all-to-all), and the same with O-015, which only cuts
  transpose bytes.
- **Multigrid with the measured inputs is the only layout at or above 1 at every $p$**, and flat in weak scaling: the asymptotic
  target is met in the model. It is compute-bound throughout ('c'), apart from the strong rows from $3 \cdot 10^5$.
- If cycles per solve grew by one per decade of $p$ (not seen: the mesh-size trend, record `a012-mg-trend-lab-12900k-2`, keeps 2 cycles to $10^{-3}$ from 40x50x60 to
  240x76x360), the weak ratio would decay slowly, 1.37 → 1.13 at $10^6$.
- On 40x50x60 the multigrid ratio is 3.3 flat in weak scaling, but that mesh fails B.3b.

## Caveats
- The model assumes an $x$-$z$ decomposition with coarse-level agglomeration. The prototype supports $1 \times 1 \times p_z$ only.
- $F$ comes from a 12900K. MG is more memory-bound than the FFT solve, and on a cluster node $F$ depends on its bandwidth per core.
- The accuracy of tol $10^{-1}$ comes from a full-window run on d1 (record `a012-acc-m60x76x90-lab-12900k`, build dd1cf9d; even a fixed single V(1,1) cycle passes). The
  final-build confirmation is d1 job 291.
