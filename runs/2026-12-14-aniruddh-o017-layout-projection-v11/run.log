## Projection v11: pimpleFoam / ours cost per unit simulated time (PROJECTED, network ASSUMED; vs stock tutorial timing unless the row says)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| v10 base (reproduced; structure absent) | strong | 12.73c | 11.45c | 7.38c | 6.73b | 4.72b | 4.68l | 5.17l |
| **v11 node share (primary)** | strong | **13.02c** | **11.87c** | **7.88c** | **7.40b** | **5.42b** | **5.78l** | **6.21l** |
| v11 raw bytes (sensitivity) | strong | 12.92c | 11.63c | 7.52c | 7.10b | 4.47b | 4.56b | 5.27l |
| v11 node share, vs fair-timing pimpleFoam | strong | 12.44c | 11.37c | 7.59c | 7.19b | 5.34b | 5.74l | 6.20l |
| v11 node share, pimpleFoam k0(p) log-linear | strong | 13.11c | 12.20c | 9.07c | 10.64b | 12.46b | 18.74l | 25.68l |
| v11 node share, pimpleFoam k0(p) power law | strong | 13.15c | 12.47c | 10.61c | 16.44b | 30.03b | 61.63l | 112.31l |
| v11 node share, k0 as v10 (item 2 off) | strong | 13.00c | 11.82c | 7.75c | 7.13b | 5.03b | 5.12l | 5.30l |
| v11 node share, no FP64 levels (A-054 off) | strong | 13.03c | 11.88c | 7.88c | 7.41b | 5.43b | 5.79l | 6.22l |
| v10 published (check) | strong | 12.73 | 11.45 | 7.38 | 6.73 | 4.72 | 4.68 | 5.17 |
| v10 base (reproduced; structure absent) | weak | 11.04c | 11.05c | 11.03c | 11.03c | 11.00c | 10.99c | 10.99c |
| **v11 node share (primary)** | weak | **11.55c** | **11.62c** | **11.60c** | **11.70c** | **11.67c** | **11.68c** | **11.57c** |
| v11 raw bytes (sensitivity) | weak | 11.29c | 11.62c | 11.41c | 11.70c | 11.50c | 11.52c | 11.29c |
| v11 node share, vs fair-timing pimpleFoam | weak | 11.07c | 11.13c | 11.11c | 11.21c | 11.18c | 11.19c | 11.09c |
| v11 node share, pimpleFoam k0(p) log-linear | weak | 11.85c | 12.05c | 12.18c | 12.43c | 12.59c | 12.83c | 12.89c |
| v11 node share, pimpleFoam k0(p) power law | weak | 12.01c | 12.41c | 12.94c | 13.73c | 14.91c | 16.62c | 18.78c |
| v11 node share, k0 as v10 (item 2 off) | weak | 11.51c | 11.56c | 11.53c | 11.63c | 11.59c | 11.59c | 11.48c |
| v11 node share, no FP64 levels (A-054 off) | weak | 11.56c | 11.63c | 11.60c | 11.70c | 11.67c | 11.68c | 11.57c |
| v10 published (check) | weak | 11.04 | 11.05 | 11.03 | 11.03 | 11.00 | 10.99 | 10.99 |

## Decision B (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85; injection network (the bisection row is not an
independent check: in v10 it equalled injection by construction, so it is not reported)

| row | kind | R(1e5) | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|
| v10 base (reproduced; structure absent) | strong | 4.72 | 5.17 | PASS | 1.09 | PASS | PASS |
| v10 base (reproduced; structure absent) | weak | 11.00 | 10.99 | PASS | 1.00 | PASS | PASS |
| **v11 node share (primary)** | strong | 5.42 | 6.21 | PASS | 1.15 | PASS | PASS |
| **v11 node share (primary)** | weak | 11.67 | 11.57 | PASS | 0.99 | PASS | PASS |
| v11 raw bytes (sensitivity) | strong | 4.47 | 5.27 | PASS | 1.18 | PASS | PASS |
| v11 raw bytes (sensitivity) | weak | 11.50 | 11.29 | PASS | 0.98 | PASS | PASS |

## The primary's multigrid structure at each point (busiest rank, per V-cycle)

| kind | p | searched grid (continuous) | reference tiling | reference block | levels | agglomerations | messages | agg p2p rounds | coarsest all-gather rounds | bytes |
|---|---|---|---|---|---|---|---|---|---|---|
| strong | 1e+03 | 35x1x29 | 32x32 | 160x192 | 13 | 5 | 279 | 20.0 | 0 | 2228.9 kB |
| strong | 3e+03 | 58x1x52 | 64x48 | 80x128 | 13 | 7 | 299 | 24.0 | 0 | 1290.2 kB |
| strong | 1e+04 | 100x1x100 | 80x128 | 64x48 | 13 | 7 | 299 | 22.0 | 3 | 702.4 kB |
| strong | 3e+04 | 192x1x156 | 160x192 | 32x32 | 13 | 7 | 311 | 26.0 | 3 | 405.5 kB |
| strong | 1e+05 | 321x1x312 | 256x384 | 20x16 | 13 | 9 | 307 | 34.0 | 0 | 219.4 kB |
| strong | 3e+05 | 512x1x586 | 640x512 | 8x12 | 13 | 9 | 307 | 32.0 | 3 | 123.3 kB |
| strong | 1e+06 | 1157x1x864 | 1280x768 | 4x8 | 13 | 9 | 319 | 36.0 | 3 | 68.4 kB |
| weak | 1e+03 | 34x1x29 | 32x32 | 80x96 | 12 | 5 | 256 | 20.0 | 0 | 1084.7 kB |
| weak | 3e+03 | 60x1x50 | 55x55 | 80x96 | 9 | 1 | 192 | 10.0 | 7 | 1099.7 kB |
| weak | 1e+04 | 100x1x100 | 100x100 | 80x96 | 11 | 3 | 248 | 18.0 | 5 | 1091.4 kB |
| weak | 3e+04 | 190x1x158 | 173x173 | 80x96 | 8 | 0 | 165 | 0.0 | 15 | 1089.4 kB |
| weak | 1e+05 | 340x1x294 | 316x316 | 80x96 | 10 | 2 | 220 | 8.0 | 13 | 1084.9 kB |
| weak | 3e+05 | 610x1x492 | 548x548 | 80x96 | 10 | 2 | 220 | 8.0 | 15 | 1084.1 kB |
| weak | 1e+06 | 1160x1x862 | 1000x1000 | 80x96 | 13 | 5 | 303 | 32.0 | 5 | 1084.9 kB |

v10 reproduced by this script with pressure.structure absent: max relative difference 0.0e+00.
(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 as v9/v10)
