PHI3 (direct Poisson share of a step, 3 solves, measured median over sizes) = 0.281

### 60x76x90, no cuts, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 0.77c | 0.65b | 0.44b | 0.41b | 0.31b | 0.24l | n/a | n/a |
| x-pencil as built | weak | 0.70b | 0.64b | 0.59b | 0.53b | 0.45b | 0.37b | 0.28b | 0.63 |
| x-pencil, y-comm node-local | strong | 0.81c | 0.75c | 0.52b | 0.46b | 0.34b | 0.24l | n/a | n/a |
| x-pencil, y-comm node-local | weak | 0.80c | 0.75c | 0.68b | 0.61b | 0.51b | 0.42b | 0.31b | 0.60 |
| y-pencil, x-comm node-local | strong | 0.86c | 0.89c | 0.74c | 0.81c | 0.65b | 0.72l | 0.50l | 0.77 |
| y-pencil, x-comm node-local | weak | 0.90c | 0.90c | 0.89c | 0.87c | 0.83c | 0.74c | 0.58b | 0.70 |
| y-pencil (no node-local) | strong | 0.77c | 0.59b | 0.48b | 0.58b | 0.65b | 0.72l | 0.50l | 0.77 |
| y-pencil (no node-local) | weak | 0.69b | 0.60b | 0.59b | 0.59b | 0.59b | 0.58b | 0.58b | 0.98 |
| multigrid F=4 | strong | 0.71c | 0.70c | 0.57c | 0.61c | 0.65c | 0.85b | 1.13l | 1.75 |
| multigrid F=4 | weak | 0.70c | 0.70c | 0.70c | 0.70c | 0.70c | 0.71c | 0.71c | 1.00 |
| multigrid F=10 | strong | 0.38c | 0.39c | 0.33c | 0.38c | 0.47c | 0.69c | 1.02l | 2.18 |
| multigrid F=10 | weak | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 1.00 |
| multigrid F=14 | strong | 0.29c | 0.30c | 0.26c | 0.30c | 0.39c | 0.61c | 0.95l | 2.42 |
| multigrid F=14 | weak | 0.30c | 0.30c | 0.30c | 0.30c | 0.30c | 0.30c | 0.30c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 0.38c | 0.39c | 0.32c | 0.36c | 0.40c | 0.52b | 0.66l | 1.68 |
| multigrid F=10, iters +1/decade | weak | 0.39c | 0.39c | 0.39c | 0.38c | 0.38c | 0.38c | 0.38c | 0.99 |

### 60x76x90, O-016+ & O-015, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 1.34c | 1.24c | 0.85c | 0.77b | 0.60b | 0.52b | n/a | n/a |
| x-pencil as built | weak | 1.32c | 1.23c | 1.12c | 1.00c | 0.85b | 0.70b | 0.53b | 0.63 |
| x-pencil, y-comm node-local | strong | 1.39c | 1.30c | 0.89c | 0.80b | 0.61b | 0.52b | n/a | n/a |
| x-pencil, y-comm node-local | weak | 1.38c | 1.29c | 1.17c | 1.04c | 0.88b | 0.72b | 0.54b | 0.62 |
| y-pencil, x-comm node-local | strong | 1.56c | 1.60c | 1.36c | 1.50c | 1.66c | 1.90l | 1.43l | 0.86 |
| y-pencil, x-comm node-local | weak | 1.63c | 1.63c | 1.62c | 1.58c | 1.51c | 1.39c | 1.38c | 0.92 |
| y-pencil (no node-local) | strong | 1.35c | 1.39c | 1.18c | 1.40c | 1.66c | 1.90l | 1.43l | 0.86 |
| y-pencil (no node-local) | weak | 1.41c | 1.41c | 1.41c | 1.40c | 1.40c | 1.39c | 1.38c | 0.98 |
| multigrid F=4 | strong | 1.26c | 1.28c | 1.05c | 1.18c | 1.38c | 1.96b | 2.83l | 2.05 |
| multigrid F=4 | weak | 1.28c | 1.28c | 1.28c | 1.28c | 1.29c | 1.29c | 1.29c | 1.00 |
| multigrid F=10 | strong | 0.85c | 0.87c | 0.73c | 0.85c | 1.08c | 1.66c | 2.59l | 2.39 |
| multigrid F=10 | weak | 0.87c | 0.87c | 0.88c | 0.88c | 0.88c | 0.88c | 0.88c | 1.00 |
| multigrid F=14 | strong | 0.70c | 0.71c | 0.61c | 0.72c | 0.95c | 1.51c | 2.45l | 2.59 |
| multigrid F=14 | weak | 0.72c | 0.72c | 0.72c | 0.72c | 0.72c | 0.73c | 0.73c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 0.85c | 0.86c | 0.72c | 0.81c | 0.95c | 1.32b | 1.79l | 1.88 |
| multigrid F=10, iters +1/decade | weak | 0.87c | 0.87c | 0.87c | 0.86c | 0.86c | 0.86c | 0.85c | 0.99 |

### 40x50x60, no cuts, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 3.74c | 3.26b | 2.01b | 1.54b | 0.89b | n/a | n/a | n/a |
| x-pencil as built | weak | 1.63b | 1.47b | 1.31b | 1.14b | 0.94b | 0.74b | 0.53b | 0.57 |
| x-pencil, y-comm node-local | strong | 4.03c | 3.78b | 2.29b | 1.67b | 0.90l | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 1.84c | 1.69b | 1.50b | 1.30b | 1.05b | 0.81b | 0.57b | 0.54 |
| y-pencil, x-comm node-local | strong | 4.57c | 5.01c | 4.09b | 3.66b | 2.22l | 1.58l | 0.86l | 0.39 |
| y-pencil, x-comm node-local | weak | 2.14c | 2.13c | 2.11c | 2.05c | 1.92c | 1.66c | 1.34b | 0.70 |
| y-pencil (no node-local) | strong | 3.74c | 3.25b | 2.64b | 2.86b | 2.22l | 1.58l | 0.86l | 0.39 |
| y-pencil (no node-local) | weak | 1.61b | 1.41b | 1.40b | 1.39b | 1.39b | 1.37b | 1.34b | 0.97 |
| multigrid F=4 | strong | 3.63c | 3.89c | 2.96c | 2.75c | 2.20b | 2.30l | 2.64l | 1.20 |
| multigrid F=4 | weak | 1.65c | 1.65c | 1.66c | 1.66c | 1.66c | 1.66c | 1.66c | 1.00 |
| multigrid F=10 | strong | 2.00c | 2.23c | 1.87c | 1.93c | 1.76c | 2.05l | 2.51l | 1.43 |
| multigrid F=10 | weak | 0.92c | 0.92c | 0.93c | 0.93c | 0.93c | 0.93c | 0.93c | 1.00 |
| multigrid F=14 | strong | 1.53c | 1.74c | 1.50c | 1.61c | 1.56c | 1.91l | 2.44l | 1.57 |
| multigrid F=14 | weak | 0.71c | 0.71c | 0.72c | 0.72c | 0.72c | 0.72c | 0.72c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 2.00c | 2.21c | 1.78c | 1.72c | 1.40b | 1.43l | 1.55l | 1.11 |
| multigrid F=10, iters +1/decade | weak | 0.92c | 0.92c | 0.91c | 0.91c | 0.90c | 0.89c | 0.89c | 0.99 |

### 40x50x60, O-016+ & O-015, network: injection

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 6.69c | 6.22c | 3.86b | 2.93b | 1.75b | n/a | n/a | n/a |
| x-pencil as built | weak | 3.03c | 2.78c | 2.46c | 2.14b | 1.75b | 1.39b | 1.00b | 0.57 |
| x-pencil, y-comm node-local | strong | 6.94c | 6.51c | 4.02b | 3.01b | 1.77b | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 3.16c | 2.90c | 2.56c | 2.22c | 1.81b | 1.42b | 1.02b | 0.57 |
| y-pencil, x-comm node-local | strong | 8.22c | 9.20c | 7.84c | 7.36c | 5.76l | 4.36l | 2.48l | 0.43 |
| y-pencil, x-comm node-local | weak | 3.85c | 3.85c | 3.82c | 3.73c | 3.52c | 3.28c | 3.22c | 0.91 |
| y-pencil (no node-local) | strong | 7.13c | 7.87c | 6.71c | 7.22c | 5.76l | 4.36l | 2.48l | 0.43 |
| y-pencil (no node-local) | weak | 3.34c | 3.33c | 3.33c | 3.32c | 3.30c | 3.28c | 3.22c | 0.97 |
| multigrid F=4 | strong | 6.56c | 7.12c | 5.76c | 5.76c | 5.08c | 5.77l | 6.95l | 1.37 |
| multigrid F=4 | weak | 3.02c | 3.02c | 3.03c | 3.03c | 3.04c | 3.04c | 3.04c | 1.00 |
| multigrid F=10 | strong | 4.44c | 4.93c | 4.19c | 4.45c | 4.27c | 5.25l | 6.67l | 1.56 |
| multigrid F=10 | weak | 2.06c | 2.06c | 2.07c | 2.07c | 2.07c | 2.08c | 2.08c | 1.00 |
| multigrid F=14 | strong | 3.66c | 4.09c | 3.54c | 3.86c | 3.86c | 4.95l | 6.49l | 1.68 |
| multigrid F=14 | weak | 1.70c | 1.70c | 1.71c | 1.71c | 1.71c | 1.72c | 1.72c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 4.44c | 4.89c | 4.04c | 4.07c | 3.54c | 3.83l | 4.30l | 1.22 |
| multigrid F=10, iters +1/decade | weak | 2.06c | 2.05c | 2.04c | 2.03c | 2.03c | 2.02c | 2.01c | 0.99 |

### 60x76x90, no cuts, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 0.77c | 0.65b | 0.43b | 0.37b | 0.28b | 0.22l | n/a | n/a |
| x-pencil as built | weak | 0.70b | 0.64b | 0.57b | 0.47b | 0.37b | 0.28b | 0.20b | 0.55 |
| x-pencil, y-comm node-local | strong | 0.81c | 0.75c | 0.50b | 0.42b | 0.30b | 0.22l | n/a | n/a |
| x-pencil, y-comm node-local | weak | 0.80c | 0.75c | 0.66b | 0.53b | 0.41b | 0.31b | 0.21b | 0.52 |
| y-pencil, x-comm node-local | strong | 0.86c | 0.89c | 0.70c | 0.68b | 0.57b | 0.63l | 0.48l | 0.83 |
| y-pencil, x-comm node-local | weak | 0.90c | 0.90c | 0.85c | 0.73b | 0.58b | 0.45b | 0.38b | 0.66 |
| y-pencil (no node-local) | strong | 0.77c | 0.59b | 0.48b | 0.55b | 0.57b | 0.63l | 0.48l | 0.83 |
| y-pencil (no node-local) | weak | 0.69b | 0.60b | 0.59b | 0.57b | 0.50b | 0.45b | 0.38b | 0.76 |
| multigrid F=4 | strong | 0.71c | 0.70c | 0.57c | 0.61c | 0.65c | 0.85b | 1.13l | 1.75 |
| multigrid F=4 | weak | 0.70c | 0.70c | 0.70c | 0.70c | 0.70c | 0.71c | 0.71c | 1.00 |
| multigrid F=10 | strong | 0.38c | 0.39c | 0.33c | 0.38c | 0.47c | 0.69c | 1.02l | 2.18 |
| multigrid F=10 | weak | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 0.39c | 1.00 |
| multigrid F=14 | strong | 0.29c | 0.30c | 0.26c | 0.30c | 0.39c | 0.61c | 0.95l | 2.42 |
| multigrid F=14 | weak | 0.30c | 0.30c | 0.30c | 0.30c | 0.30c | 0.30c | 0.30c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 0.38c | 0.39c | 0.32c | 0.36c | 0.40c | 0.52b | 0.66l | 1.68 |
| multigrid F=10, iters +1/decade | weak | 0.39c | 0.39c | 0.39c | 0.38c | 0.38c | 0.38c | 0.38c | 0.99 |

### 60x76x90, O-016+ & O-015, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 1.34c | 1.24c | 0.84c | 0.75b | 0.57b | 0.51b | n/a | n/a |
| x-pencil as built | weak | 1.32c | 1.23c | 1.10c | 0.96c | 0.79b | 0.63b | 0.47b | 0.60 |
| x-pencil, y-comm node-local | strong | 1.39c | 1.30c | 0.88c | 0.78b | 0.59b | 0.51b | n/a | n/a |
| x-pencil, y-comm node-local | weak | 1.38c | 1.29c | 1.16c | 1.00c | 0.82b | 0.65b | 0.48b | 0.59 |
| y-pencil, x-comm node-local | strong | 1.56c | 1.60c | 1.34c | 1.42c | 1.57c | 1.79l | 1.39l | 0.89 |
| y-pencil, x-comm node-local | weak | 1.63c | 1.63c | 1.59c | 1.49c | 1.34c | 1.24c | 1.15c | 0.86 |
| y-pencil (no node-local) | strong | 1.35c | 1.39c | 1.18c | 1.37c | 1.57c | 1.79l | 1.39l | 0.89 |
| y-pencil (no node-local) | weak | 1.41c | 1.41c | 1.41c | 1.38c | 1.31c | 1.24c | 1.15c | 0.87 |
| multigrid F=4 | strong | 1.26c | 1.28c | 1.05c | 1.18c | 1.38c | 1.96b | 2.83l | 2.05 |
| multigrid F=4 | weak | 1.28c | 1.28c | 1.28c | 1.28c | 1.29c | 1.29c | 1.29c | 1.00 |
| multigrid F=10 | strong | 0.85c | 0.87c | 0.73c | 0.85c | 1.08c | 1.66c | 2.59l | 2.39 |
| multigrid F=10 | weak | 0.87c | 0.87c | 0.88c | 0.88c | 0.88c | 0.88c | 0.88c | 1.00 |
| multigrid F=14 | strong | 0.70c | 0.71c | 0.61c | 0.72c | 0.95c | 1.51c | 2.45l | 2.59 |
| multigrid F=14 | weak | 0.72c | 0.72c | 0.72c | 0.72c | 0.72c | 0.73c | 0.73c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 0.85c | 0.86c | 0.72c | 0.81c | 0.95c | 1.32b | 1.79l | 1.88 |
| multigrid F=10, iters +1/decade | weak | 0.87c | 0.87c | 0.87c | 0.86c | 0.86c | 0.86c | 0.85c | 0.99 |

### 40x50x60, no cuts, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 3.74c | 3.26b | 1.96b | 1.44b | 0.84b | n/a | n/a | n/a |
| x-pencil as built | weak | 1.63b | 1.47b | 1.27b | 1.03b | 0.78b | 0.58b | 0.40b | 0.51 |
| x-pencil, y-comm node-local | strong | 4.03c | 3.78b | 2.22b | 1.56b | 0.85b | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 1.84c | 1.69b | 1.45b | 1.15b | 0.86b | 0.63b | 0.42b | 0.49 |
| y-pencil, x-comm node-local | strong | 4.57c | 5.01c | 3.87b | 3.16b | 2.04l | 1.49l | 0.84l | 0.41 |
| y-pencil, x-comm node-local | weak | 2.14c | 2.13c | 2.01c | 1.71b | 1.36b | 1.05b | 0.90b | 0.66 |
| y-pencil (no node-local) | strong | 3.74c | 3.25b | 2.64b | 2.75b | 2.04l | 1.49l | 0.84l | 0.41 |
| y-pencil (no node-local) | weak | 1.61b | 1.41b | 1.40b | 1.34b | 1.19b | 1.05b | 0.90b | 0.75 |
| multigrid F=4 | strong | 3.63c | 3.89c | 2.96c | 2.75c | 2.20b | 2.30l | 2.64l | 1.20 |
| multigrid F=4 | weak | 1.65c | 1.65c | 1.66c | 1.66c | 1.66c | 1.66c | 1.66c | 1.00 |
| multigrid F=10 | strong | 2.00c | 2.23c | 1.87c | 1.93c | 1.76c | 2.05l | 2.51l | 1.43 |
| multigrid F=10 | weak | 0.92c | 0.92c | 0.93c | 0.93c | 0.93c | 0.93c | 0.93c | 1.00 |
| multigrid F=14 | strong | 1.53c | 1.74c | 1.50c | 1.61c | 1.56c | 1.91l | 2.44l | 1.57 |
| multigrid F=14 | weak | 0.71c | 0.71c | 0.72c | 0.72c | 0.72c | 0.72c | 0.72c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 2.00c | 2.21c | 1.78c | 1.72c | 1.40b | 1.43l | 1.55l | 1.11 |
| multigrid F=10, iters +1/decade | weak | 0.92c | 0.92c | 0.91c | 0.91c | 0.90c | 0.89c | 0.89c | 0.99 |

### 40x50x60, O-016+ & O-015, network: bisection m0=128

| layout | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | 1e6/1e5 |
|---|---|---|---|---|---|---|---|---|---|
| x-pencil as built | strong | 6.69c | 6.22c | 3.83b | 2.87b | 1.72b | n/a | n/a | n/a |
| x-pencil as built | weak | 3.03c | 2.78c | 2.43c | 2.07b | 1.65b | 1.28b | 0.91b | 0.55 |
| x-pencil, y-comm node-local | strong | 6.94c | 6.51c | 3.99b | 2.95b | 1.74b | n/a | n/a | n/a |
| x-pencil, y-comm node-local | weak | 3.16c | 2.90c | 2.54c | 2.14b | 1.70b | 1.31b | 0.92b | 0.54 |
| y-pencil, x-comm node-local | strong | 8.22c | 9.20c | 7.70c | 7.11c | 5.54l | 4.25l | 2.46l | 0.44 |
| y-pencil, x-comm node-local | weak | 3.85c | 3.85c | 3.76c | 3.52c | 3.13c | 2.91c | 2.68c | 0.86 |
| y-pencil (no node-local) | strong | 7.13c | 7.87c | 6.71c | 7.11c | 5.54l | 4.25l | 2.46l | 0.44 |
| y-pencil (no node-local) | weak | 3.34c | 3.33c | 3.33c | 3.26c | 3.09c | 2.91c | 2.68c | 0.87 |
| multigrid F=4 | strong | 6.56c | 7.12c | 5.76c | 5.76c | 5.08c | 5.77l | 6.95l | 1.37 |
| multigrid F=4 | weak | 3.02c | 3.02c | 3.03c | 3.03c | 3.04c | 3.04c | 3.04c | 1.00 |
| multigrid F=10 | strong | 4.44c | 4.93c | 4.19c | 4.45c | 4.27c | 5.25l | 6.67l | 1.56 |
| multigrid F=10 | weak | 2.06c | 2.06c | 2.07c | 2.07c | 2.07c | 2.08c | 2.08c | 1.00 |
| multigrid F=14 | strong | 3.66c | 4.09c | 3.54c | 3.86c | 3.86c | 4.95l | 6.49l | 1.68 |
| multigrid F=14 | weak | 1.70c | 1.70c | 1.71c | 1.71c | 1.71c | 1.72c | 1.72c | 1.00 |
| multigrid F=10, iters +1/decade | strong | 4.44c | 4.89c | 4.04c | 4.07c | 3.54c | 3.83l | 4.30l | 1.22 |
| multigrid F=10, iters +1/decade | weak | 2.06c | 2.05c | 2.04c | 2.03c | 2.03c | 2.02c | 2.01c | 0.99 |

(suffix: dominant term of ours: c compute, l latency, b bandwidth; 1e6/1e5 = ratio change over the last decade)
