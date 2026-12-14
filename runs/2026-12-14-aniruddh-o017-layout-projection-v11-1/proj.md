## Projection v11: pimpleFoam / ours cost per unit simulated time (PROJECTED, network ASSUMED; vs stock tutorial timing unless the row says)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| v10 base (reproduced; structure absent) | strong | 12.73c | 11.45c | 7.38c | 6.73b | 4.72b | 4.68l | 5.17l |
| **v11 node share (primary)** | strong | **13.02c** | **11.87c** | **7.87c** | **7.40b** | **5.42b** | **5.76l** | **6.19l** |
| v11 raw bytes (sensitivity) | strong | 12.92c | 11.63c | 7.51c | 7.09b | 4.47b | 4.55b | 5.25l |
| v11 node share, vs fair-timing pimpleFoam | strong | 12.44c | 11.37c | 7.58c | 7.18b | 5.34b | 5.72l | 6.18l |
| v11 node share, pimpleFoam k0(p) log-linear | strong | 13.11c | 12.20c | 9.06c | 10.63b | 12.46b | 18.69l | 25.60l |
| v11 node share, pimpleFoam k0(p) power law | strong | 13.15c | 12.47c | 10.60c | 16.42b | 30.03b | 61.47l | 111.93l |
| v11 node share, k0 as v10 (item 2 off) | strong | 13.00c | 11.82c | 7.75c | 7.13b | 5.03b | 5.11l | 5.28l |
| v11 node share, no FP64 levels (A-054 off) | strong | 13.03c | 11.88c | 7.88c | 7.40b | 5.43b | 5.77l | 6.20l |
| v10 published (check) | strong | 12.73 | 11.45 | 7.38 | 6.73 | 4.72 | 4.68 | 5.17 |
| v10 base (reproduced; structure absent) | weak | 11.04c | 11.05c | 11.03c | 11.03c | 11.00c | 10.99c | 10.99c |
| **v11 node share (primary)** | weak | **11.55c** | **11.61c** | **11.59c** | **11.63c** | **11.61c** | **11.66c** | **11.56c** |
| v11 raw bytes (sensitivity) | weak | 11.29c | 11.61c | 11.40c | 11.49c | 11.43c | 11.50c | 11.28c |
| v11 node share, vs fair-timing pimpleFoam | weak | 11.07c | 11.12c | 11.10c | 11.15c | 11.12c | 11.17c | 11.08c |
| v11 node share, pimpleFoam k0(p) log-linear | weak | 11.85c | 12.04c | 12.18c | 12.35c | 12.53c | 12.81c | 12.88c |
| v11 node share, pimpleFoam k0(p) power law | weak | 12.01c | 12.41c | 12.94c | 13.65c | 14.83c | 16.60c | 18.77c |
| v11 node share, k0 as v10 (item 2 off) | weak | 11.51c | 11.56c | 11.53c | 11.56c | 11.53c | 11.57c | 11.47c |
| v11 node share, no FP64 levels (A-054 off) | weak | 11.56c | 11.62c | 11.60c | 11.64c | 11.62c | 11.67c | 11.57c |
| v10 published (check) | weak | 11.04 | 11.05 | 11.03 | 11.03 | 11.00 | 10.99 | 10.99 |

## Decision B (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85; injection network (the bisection row is not an
independent check: in v10 it equalled injection by construction, so it is not reported)

| row | kind | R(1e5) | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|
| v10 base (reproduced; structure absent) | strong | 4.72 | 5.17 | PASS | 1.09 | PASS | PASS |
| v10 base (reproduced; structure absent) | weak | 11.00 | 10.99 | PASS | 1.00 | PASS | PASS |
| **v11 node share (primary)** | strong | 5.42 | 6.19 | PASS | 1.14 | PASS | PASS |
| **v11 node share (primary)** | weak | 11.61 | 11.56 | PASS | 1.00 | PASS | PASS |
| v11 raw bytes (sensitivity) | strong | 4.47 | 5.25 | PASS | 1.17 | PASS | PASS |
| v11 raw bytes (sensitivity) | weak | 11.43 | 11.28 | PASS | 0.99 | PASS | PASS |

## The primary's multigrid structure at each point (busiest rank, per V-cycle)

| kind | p | searched grid (continuous) | reference tiling | reference block | levels | agglomerations | messages | agg p2p rounds | coarsest all-gather rounds | bytes |
|---|---|---|---|---|---|---|---|---|---|---|
| strong | 1e+03 | 35x1x29 | 32x32 | 160x192 | 13 | 5 | 279 | 20.0 | 0 | 2228.9 kB |
| strong | 3e+03 | 58x1x52 | 64x48 | 80x128 | 13 | 7 | 299 | 24.0 | 0 | 1290.2 kB |
| strong | 1e+04 | 100x1x100 | 80x128 | 64x48 | 13 | 7 | 301 | 22.0 | 3 | 702.5 kB |
| strong | 3e+04 | 192x1x156 | 160x192 | 32x32 | 13 | 7 | 313 | 26.0 | 3 | 405.6 kB |
| strong | 1e+05 | 321x1x312 | 256x384 | 20x16 | 13 | 9 | 307 | 34.0 | 0 | 219.4 kB |
| strong | 3e+05 | 512x1x586 | 640x512 | 8x12 | 13 | 9 | 309 | 32.0 | 3 | 123.4 kB |
| strong | 1e+06 | 1157x1x864 | 1280x768 | 4x8 | 13 | 9 | 321 | 36.0 | 3 | 68.4 kB |
| weak | 1e+03 | 34x1x29 | 32x32 | 80x96 | 12 | 5 | 256 | 20.0 | 0 | 1084.7 kB |
| weak | 3e+03 | 60x1x50 | 55x55 | 80x96 | 9 | 1 | 196 | 10.0 | 7 | 1099.7 kB |
| weak | 1e+04 | 100x1x100 | 100x100 | 80x96 | 11 | 3 | 252 | 18.0 | 5 | 1091.4 kB |
| weak | 3e+04 | 190x1x158 | 174x174 | 80x96 | 10 | 3 | 228 | 12.0 | 10 | 1083.2 kB |
| weak | 1e+05 | 340x1x294 | 315x315 | 80x96 | 11 | 4 | 256 | 26.0 | 6 | 1087.2 kB |
| weak | 3e+05 | 610x1x492 | 549x549 | 80x96 | 10 | 3 | 228 | 16.0 | 12 | 1086.0 kB |
| weak | 1e+06 | 1160x1x862 | 1000x1000 | 80x96 | 13 | 5 | 307 | 32.0 | 5 | 1085.0 kB |

v10 reproduced by this script with pressure.structure absent: max relative difference 0.0e+00.
(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 as v9/v10)

## Sensitivity (not gated): weak reference q 3-smooth nearest sqrt(p), node share

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| v11.1 node share, weak q 3-smooth | weak | 11.55c | 11.58c | 11.53c | 11.57c | 11.55c | 11.50c | 11.45c |
| relative to the primary | weak | +0.00% | -0.29% | -0.53% | -0.57% | -0.47% | -1.39% | -0.97% |

## v11.1 against v11 (relative change of R; pre-registered: weak 3e4-3e5 0 to -3 %, other weak points and strong < 1 %)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| v10 base (reproduced; structure absent) | strong | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% |
| **v11 node share (primary)** | strong | +0.00% | +0.00% | -0.04% | -0.10% | +0.00% | -0.26% | -0.33% |
| v11 raw bytes (sensitivity) | strong | +0.00% | +0.00% | -0.08% | -0.16% | +0.00% | -0.32% | -0.45% |
| v11 node share, vs fair-timing pimpleFoam | strong | +0.00% | +0.00% | -0.04% | -0.10% | +0.00% | -0.26% | -0.33% |
| v11 node share, pimpleFoam k0(p) log-linear | strong | +0.00% | +0.00% | -0.04% | -0.10% | +0.00% | -0.26% | -0.33% |
| v11 node share, pimpleFoam k0(p) power law | strong | +0.00% | +0.00% | -0.04% | -0.10% | +0.00% | -0.26% | -0.33% |
| v11 node share, k0 as v10 (item 2 off) | strong | +0.00% | +0.00% | -0.04% | -0.09% | +0.00% | -0.23% | -0.28% |
| v11 node share, no FP64 levels (A-054 off) | strong | +0.00% | +0.00% | -0.04% | -0.10% | +0.00% | -0.26% | -0.33% |
| v10 base (reproduced; structure absent) | weak | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% | +0.00% |
| **v11 node share (primary)** | weak | +0.00% | -0.04% | -0.04% | -0.60% | -0.49% | -0.16% | -0.04% |
| v11 raw bytes (sensitivity) | weak | +0.00% | -0.07% | -0.07% | -1.85% | -0.62% | -0.10% | -0.07% |
| v11 node share, vs fair-timing pimpleFoam | weak | +0.00% | -0.04% | -0.04% | -0.60% | -0.49% | -0.16% | -0.04% |
| v11 node share, pimpleFoam k0(p) log-linear | weak | +0.00% | -0.04% | -0.04% | -0.60% | -0.49% | -0.16% | -0.04% |
| v11 node share, pimpleFoam k0(p) power law | weak | +0.00% | -0.04% | -0.04% | -0.60% | -0.49% | -0.16% | -0.04% |
| v11 node share, k0 as v10 (item 2 off) | weak | +0.00% | -0.04% | -0.04% | -0.60% | -0.49% | -0.15% | -0.04% |
| v11 node share, no FP64 levels (A-054 off) | weak | +0.00% | -0.04% | -0.04% | -0.58% | -0.43% | -0.09% | -0.04% |
