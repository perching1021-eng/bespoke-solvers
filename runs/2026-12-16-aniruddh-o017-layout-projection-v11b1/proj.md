## Projection v11b.1: pimpleFoam / ours cost per unit simulated time (PROJECTED, network ASSUMED; vs fair-timing pimpleFoam unless the row says)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | strong | **9.70c** | **8.90c** | **6.19c** | **5.66b** | **4.22b** | **4.43l** | **4.84l** |
| v11b.1 raw bytes, vs fair-timing pimpleFoam (sensitivity) | strong | 9.52c | 8.67c | 5.72c | 5.04b | 2.76b | 3.08b | 3.14b |
| v11b.1 node share, vs stock tutorial timing | strong | 10.16c | 9.30c | 6.43c | 5.83b | 4.29b | 4.46l | 4.86l |
| v11b.1 node share, fair, pimpleFoam k0(p) log-linear | strong | 9.77c | 9.15c | 7.16c | 8.21b | 9.79b | 14.45l | 20.06l |
| v11b.1 node share, fair, pimpleFoam k0(p) power law | strong | 9.81c | 9.37c | 8.42c | 12.77b | 23.69b | 47.60l | 87.76l |
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | weak | **8.63c** | **8.63c** | **8.64c** | **8.67c** | **8.64c** | **8.69c** | **8.64c** |
| v11b.1 raw bytes, vs fair-timing pimpleFoam (sensitivity) | weak | 8.19c | 8.63c | 8.37c | 8.48c | 8.46c | 8.53c | 8.23c |
| v11b.1 node share, vs stock tutorial timing | weak | 9.01c | 9.01c | 9.02c | 9.05c | 9.02c | 9.06c | 9.01c |
| v11b.1 node share, fair, pimpleFoam k0(p) log-linear | weak | 8.86c | 8.97c | 9.10c | 9.23c | 9.36c | 9.58c | 9.67c |
| v11b.1 node share, fair, pimpleFoam k0(p) power law | weak | 8.99c | 9.25c | 9.69c | 10.24c | 11.15c | 12.52c | 14.26c |

## Decision B (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85; injection network (the bisection row is not an
independent check: in v10 it equalled injection by construction, so it is not reported)

| row | kind | R(1e5) | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | strong | 4.22 | 4.84 | PASS | 1.15 | PASS | PASS |
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | weak | 8.64 | 8.64 | PASS | 1.00 | PASS | PASS |
| v11b.1 raw bytes, vs fair-timing pimpleFoam (sensitivity) | strong | 2.76 | 3.14 | PASS | 1.14 | PASS | PASS |
| v11b.1 raw bytes, vs fair-timing pimpleFoam (sensitivity) | weak | 8.46 | 8.23 | PASS | 0.97 | PASS | PASS |
| v11b.1 node share, vs stock tutorial timing | strong | 4.29 | 4.86 | PASS | 1.13 | PASS | PASS |
| v11b.1 node share, vs stock tutorial timing | weak | 9.02 | 9.01 | PASS | 1.00 | PASS | PASS |

## The primary's multigrid structure at each point (busiest rank, per V-cycle)

| kind | p | searched grid (continuous) | reference tiling | reference block | levels | agglomerations | messages | agg p2p rounds | coarsest all-gather rounds | bytes |
|---|---|---|---|---|---|---|---|---|---|---|
| strong | 1e+03 | 36x1x28 | 32x32 | 240x192 | 13 | 7 | 258 | 20.0 | 0 | 2047.5 kB |
| strong | 3e+03 | 60x1x50 | 48x64 | 160x96 | 13 | 6 | 266 | 24.0 | 0 | 1193.9 kB |
| strong | 1e+04 | 110x1x91 | 80x128 | 96x48 | 13 | 7 | 295 | 22.0 | 3 | 665.5 kB |
| strong | 3e+04 | 192x1x156 | 160x192 | 48x32 | 13 | 8 | 310 | 26.0 | 3 | 396.3 kB |
| strong | 1e+05 | 400x1x250 | 256x384 | 30x16 | 13 | 11 | 282 | 34.0 | 0 | 217.1 kB |
| strong | 3e+05 | 660x1x455 | 384x768 | 20x8 | 13 | 10 | 291 | 38.0 | 0 | 134.9 kB |
| strong | 1e+06 | 1033x1x968 | 960x1024 | 8x6 | 13 | 10 | 305 | 36.0 | 3 | 79.2 kB |
| weak | 1e+03 | 35x1x29 | 32x32 | 120x96 | 12 | 7 | 234 | 20.0 | 0 | 1008.6 kB |
| weak | 3e+03 | 60x1x50 | 55x55 | 120x96 | 9 | 1 | 195 | 10.0 | 7 | 1039.8 kB |
| weak | 1e+04 | 110x1x91 | 100x100 | 120x96 | 11 | 5 | 255 | 18.0 | 5 | 1010.8 kB |
| weak | 3e+04 | 192x1x156 | 174x174 | 120x96 | 10 | 4 | 228 | 12.0 | 10 | 1008.2 kB |
| weak | 1e+05 | 330x1x303 | 315x315 | 120x96 | 11 | 4 | 252 | 26.0 | 6 | 1023.1 kB |
| weak | 3e+05 | 589x1x509 | 549x549 | 120x96 | 10 | 3 | 225 | 16.0 | 12 | 1020.9 kB |
| weak | 1e+06 | 1116x1x896 | 1000x1000 | 120x96 | 13 | 7 | 308 | 32.0 | 5 | 1008.2 kB |

(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 as v9/v10)

## v11b against v11.1 (PROJECTED; R and relative change, v11b / v11.1 - 1)

| v11b row | v11.1 row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|---|
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | v11 node share, vs fair-timing pimpleFoam | strong | 9.70 vs 12.44 (-22.0%) | 8.90 vs 11.37 (-21.7%) | 6.19 vs 7.58 (-18.4%) | 5.66 vs 7.18 (-21.2%) | 4.22 vs 5.34 (-20.9%) | 4.43 vs 5.72 (-22.5%) | 4.84 vs 6.18 (-21.6%) |
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | v11 node share, vs fair-timing pimpleFoam | weak | 8.63 vs 11.07 (-22.0%) | 8.63 vs 11.12 (-22.4%) | 8.64 vs 11.10 (-22.2%) | 8.67 vs 11.15 (-22.2%) | 8.64 vs 11.12 (-22.3%) | 8.69 vs 11.17 (-22.3%) | 8.64 vs 11.08 (-22.1%) |
| v11b.1 node share, vs stock tutorial timing | **v11 node share (primary)** | strong | 10.16 vs 13.02 (-22.0%) | 9.30 vs 11.87 (-21.7%) | 6.43 vs 7.87 (-18.4%) | 5.83 vs 7.40 (-21.2%) | 4.29 vs 5.42 (-20.9%) | 4.46 vs 5.76 (-22.5%) | 4.86 vs 6.19 (-21.6%) |
| v11b.1 node share, vs stock tutorial timing | **v11 node share (primary)** | weak | 9.01 vs 11.55 (-22.0%) | 9.01 vs 11.61 (-22.4%) | 9.02 vs 11.59 (-22.2%) | 9.05 vs 11.63 (-22.2%) | 9.02 vs 11.61 (-22.3%) | 9.06 vs 11.66 (-22.3%) | 9.01 vs 11.56 (-22.1%) |

## v11b.1 against v11b (PROJECTED; R and relative change, v11b.1 / v11b - 1)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | strong | 9.70 vs 9.66 (+0.4%) | 8.90 vs 8.85 (+0.6%) | 6.19 vs 6.17 (+0.3%) | 5.66 vs 5.69 (-0.5%) | 4.22 vs 4.33 (-2.5%) | 4.43 vs 4.58 (-3.3%) | 4.84 vs 5.06 (-4.3%) |
| **v11b.1 node share, vs fair-timing pimpleFoam (primary)** | weak | 8.63 vs 8.59 (+0.4%) | 8.63 vs 8.60 (+0.4%) | 8.64 vs 8.60 (+0.4%) | 8.67 vs 8.64 (+0.4%) | 8.64 vs 8.60 (+0.5%) | 8.69 vs 8.64 (+0.5%) | 8.64 vs 8.60 (+0.4%) |
| v11b.1 raw bytes, vs fair-timing pimpleFoam (sensitivity) | strong | 9.52 vs 9.52 (+0.1%) | 8.67 vs 8.69 (-0.2%) | 5.72 vs 5.82 (-1.8%) | 5.04 vs 5.32 (-5.3%) | 2.76 vs 3.10 (-10.7%) | 3.08 vs 3.58 (-14.0%) | 3.14 vs 3.72 (-15.6%) |
| v11b.1 raw bytes, vs fair-timing pimpleFoam (sensitivity) | weak | 8.19 vs 8.24 (-0.7%) | 8.63 vs 8.60 (+0.4%) | 8.37 vs 8.39 (-0.3%) | 8.48 vs 8.49 (-0.1%) | 8.46 vs 8.47 (-0.2%) | 8.53 vs 8.53 (-0.0%) | 8.23 vs 8.29 (-0.8%) |
| v11b.1 node share, vs stock tutorial timing | strong | 10.16 vs 10.11 (+0.4%) | 9.30 vs 9.25 (+0.6%) | 6.43 vs 6.41 (+0.3%) | 5.83 vs 5.86 (-0.5%) | 4.29 vs 4.40 (-2.5%) | 4.46 vs 4.61 (-3.3%) | 4.86 vs 5.07 (-4.3%) |
| v11b.1 node share, vs stock tutorial timing | weak | 9.01 vs 8.97 (+0.4%) | 9.01 vs 8.98 (+0.4%) | 9.02 vs 8.98 (+0.4%) | 9.05 vs 9.01 (+0.4%) | 9.02 vs 8.97 (+0.5%) | 9.06 vs 9.02 (+0.5%) | 9.01 vs 8.97 (+0.4%) |
| v11b.1 node share, fair, pimpleFoam k0(p) log-linear | strong | 9.77 vs 9.73 (+0.4%) | 9.15 vs 9.10 (+0.6%) | 7.16 vs 7.14 (+0.3%) | 8.21 vs 8.25 (-0.5%) | 9.79 vs 10.04 (-2.5%) | 14.45 vs 14.94 (-3.3%) | 20.06 vs 20.96 (-4.3%) |
| v11b.1 node share, fair, pimpleFoam k0(p) log-linear | weak | 8.86 vs 8.82 (+0.4%) | 8.97 vs 8.93 (+0.4%) | 9.10 vs 9.06 (+0.4%) | 9.23 vs 9.19 (+0.4%) | 9.36 vs 9.31 (+0.5%) | 9.58 vs 9.53 (+0.5%) | 9.67 vs 9.63 (+0.4%) |
| v11b.1 node share, fair, pimpleFoam k0(p) power law | strong | 9.81 vs 9.76 (+0.4%) | 9.37 vs 9.32 (+0.6%) | 8.42 vs 8.39 (+0.3%) | 12.77 vs 12.84 (-0.5%) | 23.69 vs 24.30 (-2.5%) | 47.60 vs 49.20 (-3.3%) | 87.76 vs 91.69 (-4.3%) |
| v11b.1 node share, fair, pimpleFoam k0(p) power law | weak | 8.99 vs 8.95 (+0.4%) | 9.25 vs 9.22 (+0.4%) | 9.69 vs 9.65 (+0.4%) | 10.24 vs 10.20 (+0.4%) | 11.15 vs 11.09 (+0.5%) | 12.52 vs 12.46 (+0.5%) | 14.26 vs 14.20 (+0.4%) |

The primary equals the desk check's corrected row (a072-mg-bytes-residual-desk) to 1e-9 at every point.

## Ours' busiest-rank multigrid bytes per cycle vs the model (host6 job 021; results/v11b1/out/structure_constants.json)

| np | measured (max) | v11b model (24.641, z faces nx) | ratio | v11b.1 model (23.074) | ratio |
|---|---|---|---|---|---|
| 4 | 1019610 | 1047253 | 0.974 | 1022176 | 0.997 |
| 16 | 589205 | 566749 | 1.040 | 587616 | 1.003 |
| 64 | 392000 | 344977 | 1.136 | 387642 | 1.011 |

Blocks in the calibration: b8, b12, b16, b48, b64, b96, d1x16; excluded by the spread rule: b32, b36. Structure constants: refitted (outside 5 % at some np) (host6 job 021 counts, results/v11bcnt-h6).
