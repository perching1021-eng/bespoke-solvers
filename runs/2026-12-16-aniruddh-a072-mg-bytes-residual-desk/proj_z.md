## Projection v11b: pimpleFoam / ours cost per unit simulated time (PROJECTED, network ASSUMED; vs fair-timing pimpleFoam unless the row says)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| **v11b node share, vs fair-timing pimpleFoam (primary)** | strong | **9.66c** | **8.85c** | **6.17c** | **5.69b** | **4.33b** | **4.58l** | **5.06l** |
| v11b node share, fair, MG bytes with z ghost columns + 1 exchange above an agglomeration (desk check) | strong | 9.70c | 8.90c | 6.19c | 5.66b | 4.22b | 4.43l | 4.84l |
| v11b raw bytes, vs fair-timing pimpleFoam (sensitivity) | strong | 9.52c | 8.69c | 5.82c | 5.32b | 3.10b | 3.58b | 3.72b |
| v11b node share, vs stock tutorial timing | strong | 10.11c | 9.25c | 6.41c | 5.86b | 4.40b | 4.61l | 5.07l |
| v11b node share, fair, ours' MG bytes x1.136 at p >= 64 (np 64 residual; sensitivity) | strong | 9.52c | 8.66c | 5.97c | 5.46b | 4.16b | 4.43l | 4.94l |
| v11b node share, fair, pimpleFoam k0(p) log-linear | strong | 9.73c | 9.10c | 7.14c | 8.25b | 10.04b | 14.94l | 20.96l |
| v11b node share, fair, pimpleFoam k0(p) power law | strong | 9.76c | 9.32c | 8.39c | 12.84b | 24.30b | 49.20l | 91.69l |
| **v11b node share, vs fair-timing pimpleFoam (primary)** | weak | **8.59c** | **8.60c** | **8.60c** | **8.64c** | **8.60c** | **8.64c** | **8.60c** |
| v11b node share, fair, MG bytes with z ghost columns + 1 exchange above an agglomeration (desk check) | weak | 8.63c | 8.63c | 8.64c | 8.67c | 8.64c | 8.69c | 8.64c |
| v11b raw bytes, vs fair-timing pimpleFoam (sensitivity) | weak | 8.24c | 8.60c | 8.39c | 8.49c | 8.47c | 8.53c | 8.29c |
| v11b node share, vs stock tutorial timing | weak | 8.97c | 8.98c | 8.98c | 9.01c | 8.97c | 9.02c | 8.97c |
| v11b node share, fair, ours' MG bytes x1.136 at p >= 64 (np 64 residual; sensitivity) | weak | 8.39c | 8.39c | 8.40c | 8.43c | 8.39c | 8.44c | 8.40c |
| v11b node share, fair, pimpleFoam k0(p) log-linear | weak | 8.82c | 8.93c | 9.06c | 9.19c | 9.31c | 9.53c | 9.63c |
| v11b node share, fair, pimpleFoam k0(p) power law | weak | 8.95c | 9.22c | 9.65c | 10.20c | 11.09c | 12.46c | 14.20c |

## Decision B (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85; injection network (the bisection row is not an
independent check: in v10 it equalled injection by construction, so it is not reported)

| row | kind | R(1e5) | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|
| **v11b node share, vs fair-timing pimpleFoam (primary)** | strong | 4.33 | 5.06 | PASS | 1.17 | PASS | PASS |
| **v11b node share, vs fair-timing pimpleFoam (primary)** | weak | 8.60 | 8.60 | PASS | 1.00 | PASS | PASS |
| v11b node share, fair, MG bytes with z ghost columns + 1 exchange above an agglomeration (desk check) | strong | 4.22 | 4.84 | PASS | 1.15 | PASS | PASS |
| v11b node share, fair, MG bytes with z ghost columns + 1 exchange above an agglomeration (desk check) | weak | 8.64 | 8.64 | PASS | 1.00 | PASS | PASS |
| v11b raw bytes, vs fair-timing pimpleFoam (sensitivity) | strong | 3.10 | 3.72 | PASS | 1.20 | PASS | PASS |
| v11b raw bytes, vs fair-timing pimpleFoam (sensitivity) | weak | 8.47 | 8.29 | PASS | 0.98 | PASS | PASS |
| v11b node share, vs stock tutorial timing | strong | 4.40 | 5.07 | PASS | 1.15 | PASS | PASS |
| v11b node share, vs stock tutorial timing | weak | 8.97 | 8.97 | PASS | 1.00 | PASS | PASS |

## The primary's multigrid structure at each point (busiest rank, per V-cycle)

| kind | p | searched grid (continuous) | reference tiling | reference block | levels | agglomerations | messages | agg p2p rounds | coarsest all-gather rounds | bytes |
|---|---|---|---|---|---|---|---|---|---|---|
| strong | 1e+03 | 36x1x28 | 32x32 | 240x192 | 13 | 7 | 258 | 20.0 | 0 | 2136.7 kB |
| strong | 3e+03 | 60x1x50 | 48x64 | 160x96 | 13 | 6 | 266 | 24.0 | 0 | 1236.9 kB |
| strong | 1e+04 | 110x1x91 | 80x128 | 96x48 | 13 | 7 | 295 | 22.0 | 3 | 674.9 kB |
| strong | 3e+04 | 192x1x156 | 160x192 | 48x32 | 13 | 8 | 310 | 26.0 | 3 | 389.5 kB |
| strong | 1e+05 | 400x1x250 | 256x384 | 30x16 | 13 | 11 | 282 | 34.0 | 0 | 199.5 kB |
| strong | 3e+05 | 660x1x455 | 384x768 | 20x8 | 13 | 10 | 291 | 38.0 | 0 | 119.2 kB |
| strong | 1e+06 | 1033x1x968 | 960x1024 | 8x6 | 13 | 10 | 305 | 36.0 | 3 | 63.3 kB |
| weak | 1e+03 | 35x1x29 | 32x32 | 120x96 | 12 | 7 | 234 | 20.0 | 0 | 1033.3 kB |
| weak | 3e+03 | 60x1x50 | 55x55 | 120x96 | 9 | 1 | 195 | 10.0 | 7 | 1062.7 kB |
| weak | 1e+04 | 110x1x91 | 100x100 | 120x96 | 11 | 5 | 255 | 18.0 | 5 | 1034.5 kB |
| weak | 3e+04 | 192x1x156 | 174x174 | 120x96 | 10 | 4 | 228 | 12.0 | 10 | 1034.3 kB |
| weak | 1e+05 | 330x1x303 | 315x315 | 120x96 | 11 | 4 | 252 | 26.0 | 6 | 1052.4 kB |
| weak | 3e+05 | 589x1x509 | 549x549 | 120x96 | 10 | 3 | 225 | 16.0 | 12 | 1050.4 kB |
| weak | 1e+06 | 1116x1x896 | 1000x1000 | 120x96 | 13 | 7 | 308 | 32.0 | 5 | 1032.6 kB |

(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 as v9/v10)

## v11b against v11.1 (PROJECTED; R and relative change, v11b / v11.1 - 1)

| v11b row | v11.1 row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|---|
| **v11b node share, vs fair-timing pimpleFoam (primary)** | v11 node share, vs fair-timing pimpleFoam | strong | 9.66 vs 12.44 (-22.3%) | 8.85 vs 11.37 (-22.1%) | 6.17 vs 7.58 (-18.6%) | 5.69 vs 7.18 (-20.7%) | 4.33 vs 5.34 (-18.9%) | 4.58 vs 5.72 (-19.9%) | 5.06 vs 6.18 (-18.1%) |
| **v11b node share, vs fair-timing pimpleFoam (primary)** | v11 node share, vs fair-timing pimpleFoam | weak | 8.59 vs 11.07 (-22.3%) | 8.60 vs 11.12 (-22.7%) | 8.60 vs 11.10 (-22.5%) | 8.64 vs 11.15 (-22.5%) | 8.60 vs 11.12 (-22.7%) | 8.64 vs 11.17 (-22.7%) | 8.60 vs 11.08 (-22.4%) |
| v11b node share, vs stock tutorial timing | **v11 node share (primary)** | strong | 10.11 vs 13.02 (-22.3%) | 9.25 vs 11.87 (-22.1%) | 6.41 vs 7.87 (-18.6%) | 5.86 vs 7.40 (-20.7%) | 4.40 vs 5.42 (-18.9%) | 4.61 vs 5.76 (-19.9%) | 5.07 vs 6.19 (-18.1%) |
| v11b node share, vs stock tutorial timing | **v11 node share (primary)** | weak | 8.97 vs 11.55 (-22.3%) | 8.98 vs 11.61 (-22.7%) | 8.98 vs 11.59 (-22.5%) | 9.01 vs 11.63 (-22.5%) | 8.97 vs 11.61 (-22.7%) | 9.02 vs 11.66 (-22.7%) | 8.97 vs 11.56 (-22.4%) |

Blocks in the calibration: b8, b12, b16, b48, b64, b96, d1x16; excluded by the spread rule: b32, b36. Structure constants: refitted (outside 5 % at some np) (host6 job 021 counts, results/v11bcnt-h6).
