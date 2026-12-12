PHI3 (direct Poisson share of a step, 3 solves, measured median over sizes) = 0.281
multigrid MEASURED (A-012): {"F": 1.32, "phi_solve": 0.275, "cycles_per_solve": 2.0, "halo_planes": 8, "reductions_per_cycle": 0.5, "agglomeration": {"group": 4, "coarse_ranks": 25}}
source: Operating point 2 fixed V(2,1) cycles per solve (mg_tol 0, mg_max_cycles 2): tol 1e-1 (1 cycle) shifts eps_U+/uv+/Re_tau toward the DNS (record a012-spread-m60x76x90, Welch t -3.5/-4.1/-4.1); tol 1e-2 always takes exactly 2 cycles (2.00 cycles/solve), so fixed 2 is the same arithmetic without the per-cycle residual and reduction. F = MG / FFT poisson_solve timer 1.32 at np 5 (1.33 at np 1), record a012-mg-round3-m60x76x90-lab-12900k-2, row 'fixed 2'. One global reduction per solve (the constant) = 0.5 per cycle. Agglomeration as built (A-015, record a015-agg-tests-lab-12900k-2): groups of about 4 ranks down to the 25 x-z cells of the 5x5 coarsest grid. phi_solve and halo_planes as in v3 (o017-layout-projection-v3).

### 60x76x90, no cuts, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 0.77c | 0.65b | 0.44b | 0.41b | 0.31b | 0.24l | n/a | n/a |
| x-pencil as built | weak | 0.70b | 0.64b | 0.59b | 0.53b | 0.45b | 0.37b | 0.28b | 0.63 |
| x-pencil, y-comm node-local | strong | 0.81c | 0.75c | 0.52b | 0.46b | 0.34b | 0.24l | n/a | n/a |
| x-pencil, y-comm node-local | weak | 0.80c | 0.75c | 0.68b | 0.61b | 0.51b | 0.42b | 0.31b | 0.60 |
| y-pencil, x-comm node-local | strong | 0.86c | 0.89c | 0.74c | 0.81c | 0.57l | 0.33l | n/a | n/a |
| y-pencil, x-comm node-local | weak | 0.90c | 0.90c | 0.89c | 0.87c | 0.83c | 0.74c | 0.56b | 0.68 |
| y-pencil (no node-local) | strong | 0.77c | 0.59b | 0.48b | 0.57b | 0.53b | 0.33l | n/a | n/a |
| y-pencil (no node-local) | weak | 0.69b | 0.60b | 0.59b | 0.59b | 0.57b | 0.54b | 0.45b | 0.79 |
| multigrid measured | strong | 1.18c | 1.16c | 0.92c | 0.96c | 0.99b | 1.27b | 1.69l | 1.71 |
| multigrid measured | weak | 1.15c | 1.15c | 1.16c | 1.16c | 1.16c | 1.16c | 1.16c | 1.00 |
| multigrid measured, iters +1/decade | strong | 1.18c | 1.13c | 0.83c | 0.78c | 0.66b | 0.71b | 0.79l | 1.20 |
| multigrid measured, iters +1/decade | weak | 1.15c | 1.12c | 1.09c | 1.06c | 1.03c | 1.01c | 0.98c | 0.95 |
| multigrid F=4 | strong | 0.71c | 0.70c | 0.57c | 0.61c | 0.65c | 0.85b | 1.13l | 1.75 |
| multigrid F=4 | weak | 0.70c | 0.70c | 0.70c | 0.70c | 0.70c | 0.71c | 0.71c | 1.00 |
| multigrid F=10 | strong | 0.38c | 0.39c | 0.33c | 0.38c | 0.47c | 0.69c | 1.02l | 2.18 |
| multigrid F=10 | weak | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 1.00 |

### 60x76x90, O-015, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 0.89c | 0.80c | 0.54b | 0.47b | 0.34b | 0.24l | n/a | n/a |
| x-pencil as built | weak | 0.86c | 0.79c | 0.71b | 0.63b | 0.53b | 0.43b | 0.31b | 0.59 |
| x-pencil, y-comm node-local | strong | 0.95c | 0.88c | 0.59b | 0.50b | 0.35b | 0.24l | n/a | n/a |
| x-pencil, y-comm node-local | weak | 0.94c | 0.87c | 0.78c | 0.69b | 0.57b | 0.45b | 0.33b | 0.58 |
| y-pencil, x-comm node-local | strong | 1.06c | 1.09c | 0.91c | 0.97c | 0.65b | 0.34l | n/a | n/a |
| y-pencil, x-comm node-local | weak | 1.10c | 1.10c | 1.09c | 1.06c | 0.99c | 0.87c | 0.63c | 0.64 |
| y-pencil (no node-local) | strong | 0.89c | 0.83c | 0.69c | 0.78b | 0.65b | 0.34l | n/a | n/a |
| y-pencil (no node-local) | weak | 0.84c | 0.84c | 0.84c | 0.83c | 0.80c | 0.73c | 0.58b | 0.73 |
| multigrid measured | strong | 1.18c | 1.16c | 0.92c | 0.96c | 0.99b | 1.27b | 1.69l | 1.71 |
| multigrid measured | weak | 1.15c | 1.15c | 1.16c | 1.16c | 1.16c | 1.16c | 1.16c | 1.00 |
| multigrid measured, iters +1/decade | strong | 1.18c | 1.13c | 0.83c | 0.78c | 0.66b | 0.71b | 0.79l | 1.20 |
| multigrid measured, iters +1/decade | weak | 1.15c | 1.12c | 1.09c | 1.06c | 1.03c | 1.01c | 0.98c | 0.95 |
| multigrid F=4 | strong | 0.71c | 0.70c | 0.57c | 0.61c | 0.65c | 0.85b | 1.13l | 1.75 |
| multigrid F=4 | weak | 0.70c | 0.70c | 0.70c | 0.70c | 0.70c | 0.71c | 0.71c | 1.00 |
| multigrid F=10 | strong | 0.38c | 0.39c | 0.33c | 0.38c | 0.47c | 0.69c | 1.02l | 2.18 |
| multigrid F=10 | weak | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 1.00 |

### 40x50x60, no cuts, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 3.74c | 3.26b | 2.01b | 1.54b | 0.89b | n/a | n/a | n/a |
| x-pencil as built | weak | 1.63b | 1.47b | 1.31b | 1.14b | 0.94b | 0.74b | 0.53b | 0.57 |
| x-pencil, y-comm node-local | strong | 4.03c | 3.78b | 2.29b | 1.67b | 0.90l | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 1.84c | 1.69b | 1.50b | 1.30b | 1.05b | 0.81b | 0.57b | 0.54 |
| y-pencil, x-comm node-local | strong | 4.57c | 5.01c | 4.09b | 3.66b | 1.40l | n/a | n/a | n/a |
| y-pencil, x-comm node-local | weak | 2.14c | 2.13c | 2.11c | 2.05c | 1.92c | 1.66c | 1.18b | 0.61 |
| y-pencil (no node-local) | strong | 3.74c | 3.25b | 2.62b | 2.61b | 1.27l | n/a | n/a | n/a |
| y-pencil (no node-local) | weak | 1.61b | 1.41b | 1.40b | 1.38b | 1.32b | 1.20b | 0.93b | 0.71 |
| multigrid measured | strong | 6.02c | 6.32c | 4.66c | 4.22c | 3.32b | 3.46l | 3.98l | 1.20 |
| multigrid measured | weak | 2.71c | 2.72c | 2.72c | 2.72c | 2.73c | 2.73c | 2.73c | 1.00 |
| multigrid measured, iters +1/decade | strong | 6.02c | 6.07c | 4.02c | 3.14b | 2.04b | 1.79l | 1.77l | 0.87 |
| multigrid measured, iters +1/decade | weak | 2.71c | 2.64c | 2.56c | 2.49c | 2.42c | 2.36c | 2.29c | 0.95 |
| multigrid F=4 | strong | 3.63c | 3.89c | 2.96c | 2.75c | 2.20b | 2.30l | 2.64l | 1.20 |
| multigrid F=4 | weak | 1.65c | 1.65c | 1.66c | 1.66c | 1.66c | 1.66c | 1.66c | 1.00 |
| multigrid F=10 | strong | 2.00c | 2.23c | 1.87c | 1.93c | 1.76c | 2.05l | 2.51l | 1.43 |
| multigrid F=10 | weak | 0.92c | 0.92c | 0.93c | 0.93c | 0.93c | 0.93c | 0.93c | 1.00 |

### 40x50x60, O-015, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 4.40c | 3.97b | 2.36b | 1.69b | 0.92b | n/a | n/a | n/a |
| x-pencil as built | weak | 1.97c | 1.79c | 1.56b | 1.34b | 1.07b | 0.83b | 0.58b | 0.54 |
| x-pencil, y-comm node-local | strong | 4.71c | 4.35c | 2.55b | 1.78b | 0.93l | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 2.14c | 1.94c | 1.70b | 1.44b | 1.14b | 0.87b | 0.60b | 0.52 |
| y-pencil, x-comm node-local | strong | 5.58c | 6.22c | 5.10c | 4.25c | 1.46l | n/a | n/a | n/a |
| y-pencil, x-comm node-local | weak | 2.61c | 2.60c | 2.58c | 2.50c | 2.30c | 1.94c | 1.31c | 0.57 |
| y-pencil (no node-local) | strong | 4.28c | 4.64c | 3.76b | 3.42b | 1.39l | n/a | n/a | n/a |
| y-pencil (no node-local) | weak | 2.00c | 1.98c | 1.97c | 1.92c | 1.81c | 1.59c | 1.15b | 0.64 |
| multigrid measured | strong | 6.02c | 6.32c | 4.66c | 4.22c | 3.32b | 3.46l | 3.98l | 1.20 |
| multigrid measured | weak | 2.71c | 2.72c | 2.72c | 2.72c | 2.73c | 2.73c | 2.73c | 1.00 |
| multigrid measured, iters +1/decade | strong | 6.02c | 6.07c | 4.02c | 3.14b | 2.04b | 1.79l | 1.77l | 0.87 |
| multigrid measured, iters +1/decade | weak | 2.71c | 2.64c | 2.56c | 2.49c | 2.42c | 2.36c | 2.29c | 0.95 |
| multigrid F=4 | strong | 3.63c | 3.89c | 2.96c | 2.75c | 2.20b | 2.30l | 2.64l | 1.20 |
| multigrid F=4 | weak | 1.65c | 1.65c | 1.66c | 1.66c | 1.66c | 1.66c | 1.66c | 1.00 |
| multigrid F=10 | strong | 2.00c | 2.23c | 1.87c | 1.93c | 1.76c | 2.05l | 2.51l | 1.43 |
| multigrid F=10 | weak | 0.92c | 0.92c | 0.93c | 0.93c | 0.93c | 0.93c | 0.93c | 1.00 |

### 60x76x90, no cuts, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 0.77c | 0.65b | 0.43b | 0.37b | 0.28b | 0.22l | n/a | n/a |
| x-pencil as built | weak | 0.70b | 0.64b | 0.57b | 0.47b | 0.37b | 0.28b | 0.20b | 0.55 |
| x-pencil, y-comm node-local | strong | 0.81c | 0.75c | 0.50b | 0.42b | 0.30b | 0.22l | n/a | n/a |
| x-pencil, y-comm node-local | weak | 0.80c | 0.75c | 0.66b | 0.53b | 0.41b | 0.31b | 0.21b | 0.52 |
| y-pencil, x-comm node-local | strong | 0.86c | 0.89c | 0.70c | 0.68b | 0.47b | 0.30l | n/a | n/a |
| y-pencil, x-comm node-local | weak | 0.90c | 0.90c | 0.85c | 0.73b | 0.58b | 0.45b | 0.31b | 0.53 |
| y-pencil (no node-local) | strong | 0.77c | 0.59b | 0.48b | 0.52b | 0.46b | 0.30l | n/a | n/a |
| y-pencil (no node-local) | weak | 0.69b | 0.60b | 0.59b | 0.54b | 0.46b | 0.38b | 0.28b | 0.61 |
| multigrid measured | strong | 1.18c | 1.16c | 0.92c | 0.96c | 0.99b | 1.27b | 1.69l | 1.71 |
| multigrid measured | weak | 1.15c | 1.15c | 1.16c | 1.16c | 1.16c | 1.16c | 1.16c | 1.00 |
| multigrid measured, iters +1/decade | strong | 1.18c | 1.13c | 0.83c | 0.78c | 0.66b | 0.71b | 0.79l | 1.20 |
| multigrid measured, iters +1/decade | weak | 1.15c | 1.12c | 1.09c | 1.06c | 1.03c | 1.01c | 0.98c | 0.95 |
| multigrid F=4 | strong | 0.71c | 0.70c | 0.57c | 0.61c | 0.65c | 0.85b | 1.13l | 1.75 |
| multigrid F=4 | weak | 0.70c | 0.70c | 0.70c | 0.70c | 0.70c | 0.71c | 0.71c | 1.00 |
| multigrid F=10 | strong | 0.38c | 0.39c | 0.33c | 0.38c | 0.47c | 0.69c | 1.02l | 2.18 |
| multigrid F=10 | weak | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 1.00 |

### 60x76x90, O-015, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 0.89c | 0.80c | 0.53b | 0.45b | 0.32b | 0.24l | n/a | n/a |
| x-pencil as built | weak | 0.86c | 0.79c | 0.70b | 0.59b | 0.47b | 0.36b | 0.25b | 0.55 |
| x-pencil, y-comm node-local | strong | 0.95c | 0.88c | 0.58b | 0.48b | 0.33b | 0.24l | n/a | n/a |
| x-pencil, y-comm node-local | weak | 0.94c | 0.87c | 0.76c | 0.64b | 0.50b | 0.38b | 0.26b | 0.53 |
| y-pencil, x-comm node-local | strong | 1.06c | 1.09c | 0.89c | 0.87c | 0.60b | 0.33l | n/a | n/a |
| y-pencil, x-comm node-local | weak | 1.10c | 1.10c | 1.06c | 0.95c | 0.79c | 0.63b | 0.43b | 0.54 |
| y-pencil (no node-local) | strong | 0.89c | 0.83c | 0.69c | 0.74b | 0.60b | 0.33l | n/a | n/a |
| y-pencil (no node-local) | weak | 0.84c | 0.84c | 0.83c | 0.77c | 0.68b | 0.57b | 0.42b | 0.61 |
| multigrid measured | strong | 1.18c | 1.16c | 0.92c | 0.96c | 0.99b | 1.27b | 1.69l | 1.71 |
| multigrid measured | weak | 1.15c | 1.15c | 1.16c | 1.16c | 1.16c | 1.16c | 1.16c | 1.00 |
| multigrid measured, iters +1/decade | strong | 1.18c | 1.13c | 0.83c | 0.78c | 0.66b | 0.71b | 0.79l | 1.20 |
| multigrid measured, iters +1/decade | weak | 1.15c | 1.12c | 1.09c | 1.06c | 1.03c | 1.01c | 0.98c | 0.95 |
| multigrid F=4 | strong | 0.71c | 0.70c | 0.57c | 0.61c | 0.65c | 0.85b | 1.13l | 1.75 |
| multigrid F=4 | weak | 0.70c | 0.70c | 0.70c | 0.70c | 0.70c | 0.71c | 0.71c | 1.00 |
| multigrid F=10 | strong | 0.38c | 0.39c | 0.33c | 0.38c | 0.47c | 0.69c | 1.02l | 2.18 |
| multigrid F=10 | weak | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 1.00 |

### 40x50x60, no cuts, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 3.74c | 3.26b | 1.96b | 1.44b | 0.84b | n/a | n/a | n/a |
| x-pencil as built | weak | 1.63b | 1.47b | 1.27b | 1.03b | 0.78b | 0.58b | 0.40b | 0.51 |
| x-pencil, y-comm node-local | strong | 4.03c | 3.78b | 2.22b | 1.56b | 0.85b | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 1.84c | 1.69b | 1.45b | 1.15b | 0.86b | 0.63b | 0.42b | 0.49 |
| y-pencil, x-comm node-local | strong | 4.57c | 5.01c | 3.87b | 3.16b | 1.28l | n/a | n/a | n/a |
| y-pencil, x-comm node-local | weak | 2.14c | 2.13c | 2.01c | 1.71b | 1.36b | 1.03b | 0.68b | 0.50 |
| y-pencil (no node-local) | strong | 3.74c | 3.25b | 2.54b | 2.35b | 1.17l | n/a | n/a | n/a |
| y-pencil (no node-local) | weak | 1.61b | 1.41b | 1.36b | 1.22b | 1.04b | 0.84b | 0.60b | 0.58 |
| multigrid measured | strong | 6.02c | 6.32c | 4.66c | 4.22c | 3.32b | 3.46l | 3.98l | 1.20 |
| multigrid measured | weak | 2.71c | 2.72c | 2.72c | 2.72c | 2.73c | 2.73c | 2.73c | 1.00 |
| multigrid measured, iters +1/decade | strong | 6.02c | 6.07c | 4.02c | 3.14b | 2.04b | 1.79l | 1.77l | 0.87 |
| multigrid measured, iters +1/decade | weak | 2.71c | 2.64c | 2.56c | 2.49c | 2.42c | 2.36c | 2.29c | 0.95 |
| multigrid F=4 | strong | 3.63c | 3.89c | 2.96c | 2.75c | 2.20b | 2.30l | 2.64l | 1.20 |
| multigrid F=4 | weak | 1.65c | 1.65c | 1.66c | 1.66c | 1.66c | 1.66c | 1.66c | 1.00 |
| multigrid F=10 | strong | 2.00c | 2.23c | 1.87c | 1.93c | 1.76c | 2.05l | 2.51l | 1.43 |
| multigrid F=10 | weak | 0.92c | 0.92c | 0.93c | 0.93c | 0.93c | 0.93c | 0.93c | 1.00 |

### 40x50x60, O-015, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 4.40c | 3.97b | 2.32b | 1.63b | 0.90b | n/a | n/a | n/a |
| x-pencil as built | weak | 1.97c | 1.79c | 1.53b | 1.26b | 0.96b | 0.72b | 0.49b | 0.51 |
| x-pencil, y-comm node-local | strong | 4.71c | 4.35c | 2.50b | 1.71b | 0.90b | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 2.14c | 1.94c | 1.66b | 1.35b | 1.02b | 0.75b | 0.50b | 0.49 |
| y-pencil, x-comm node-local | strong | 5.58c | 6.22c | 4.93c | 3.90b | 1.39l | n/a | n/a | n/a |
| y-pencil, x-comm node-local | weak | 2.61c | 2.60c | 2.50c | 2.23c | 1.85c | 1.43b | 0.93b | 0.50 |
| y-pencil (no node-local) | strong | 4.28c | 4.64c | 3.68b | 3.20b | 1.33l | n/a | n/a | n/a |
| y-pencil (no node-local) | weak | 2.00c | 1.98c | 1.93c | 1.77c | 1.52b | 1.23b | 0.85b | 0.56 |
| multigrid measured | strong | 6.02c | 6.32c | 4.66c | 4.22c | 3.32b | 3.46l | 3.98l | 1.20 |
| multigrid measured | weak | 2.71c | 2.72c | 2.72c | 2.72c | 2.73c | 2.73c | 2.73c | 1.00 |
| multigrid measured, iters +1/decade | strong | 6.02c | 6.07c | 4.02c | 3.14b | 2.04b | 1.79l | 1.77l | 0.87 |
| multigrid measured, iters +1/decade | weak | 2.71c | 2.64c | 2.56c | 2.49c | 2.42c | 2.36c | 2.29c | 0.95 |
| multigrid F=4 | strong | 3.63c | 3.89c | 2.96c | 2.75c | 2.20b | 2.30l | 2.64l | 1.20 |
| multigrid F=4 | weak | 1.65c | 1.65c | 1.66c | 1.66c | 1.66c | 1.66c | 1.66c | 1.00 |
| multigrid F=10 | strong | 2.00c | 2.23c | 1.87c | 1.93c | 1.76c | 2.05l | 2.51l | 1.43 |
| multigrid F=10 | weak | 0.92c | 0.92c | 0.93c | 0.93c | 0.93c | 0.93c | 0.93c | 1.00 |

(suffix: dominant term of ours: c compute, l latency, b bandwidth; 1e6/1e5 = ratio change over the last decade)
