# T-019 projection tables (PROJECTED; network ASSUMED = spec.json unless stated)

Latency exposure (measured, O-004, stock np 4, 20 us injected): OpenFOAM 1.00, ours 1.04.

## Calibration (np 4, 1 x 2 x 2, per step and rank, start-up cancelled)

| code | size | cells | t_step ms | t_mpi ms | c_cell ns | p2p msgs | p2p kB | face cells y / z | collectives | all-to-alls | a2a kB |
|---|---|---|---|---|---|---|---|---|---|---|---|
| openfoam | stock | 6e+04 | 45.76 | 4.38 | 2759 | 1822 | 4604 | 600 / 2000 | 386.6 | 0.0 | 0 |
| openfoam | x4 | 2.4e+05 | 247.44 | 8.62 | 3980 | 2112 | 11506 | 2400 / 4000 | 406.4 | 0.0 | 0 |
| openfoam | x16 | 9.6e+05 | 1246.84 | 33.53 | 5055 | 2379 | 31728 | 9600 / 8000 | 414.2 | 0.0 | 0 |
| ours | stock | 1.2e+05 | 10.19 | 0.90 | 310 | 50 | 853 | 1200 / 2000 | 4.0 | 12.0 | 1440 |
| ours | x4 | 4.8e+05 | 52.79 | 4.63 | 401 | 50 | 2121 | 4800 / 4000 | 4.0 | 12.0 | 5760 |
| ours | x16 | 1.92e+06 | 241.02 | 21.08 | 458 | 50 | 5922 | 19200 / 8000 | 4.0 | 12.0 | 23040 |

openfoam: bytes per face cell per step y 1798, z 1798; messages per neighbour per step 701; collectives fit k0 = 279 + 6.90 log2 N
  - stock: halo bytes measured 4604 kB, geometric model 4676 kB (+1.6 %)
  - x4: halo bytes measured 11506 kB, geometric model 11510 kB (+0.0 %)
  - x16: halo bytes measured 31728 kB, geometric model 31652 kB (-0.2 %)

ours: bytes per face cell per step y 175, z 321; messages per neighbour per step 17; collectives fit k0 = 4 + 0.00 log2 N; all-to-all bytes factor f = 1.000
  - stock: halo bytes measured 853 kB, geometric model 851 kB (-0.2 %)
  - x4: halo bytes measured 2121 kB, geometric model 2122 kB (+0.1 %)
  - x16: halo bytes measured 5922 kB, geometric model 5922 kB (-0.0 %)

## Projection (spec network). Efficiency relative to 1e3 ranks. Cost = core-s per eddy turnover per stock box.

| variant | code | kind | p | cells/rank | grid px x py x pz | halo/n | T_step ms | compute | latency | bandwidth | eff | dominant | cost/box |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B central | openfoam | strong | 1e+03 | 1e+06 | 38 x 1 x 26 | 0.03 | 5.27e+03 | 5.06e+03 | 18.1 | 195 | 1.00 | compute | 200 |
| B central | openfoam | strong | 1e+04 | 1e+05 | 110 x 1 x 91 | 0.09 | 483 | 398 | 22.7 | 61.8 | 1.09 | compute | 183 |
| B central | openfoam | strong | 1e+05 | 1e+04 | 259 x 2 x 193 | 0.24 | 70.9 | 27.6 | 26.8 | 16.6 | 0.74 | compute | 269 |
| B central | openfoam | weak | 1e+03 | 2.4e+05 | 34 x 1 x 29 | 0.06 | 1.33e+03 | 1.21e+03 | 18.1 | 95.9 | 1.00 | compute | 210 |
| B central | openfoam | weak | 1e+04 | 2.4e+05 | 112 x 1 x 89 | 0.06 | 1.33e+03 | 1.21e+03 | 23 | 95.7 | 1.00 | compute | 211 |
| B central | openfoam | weak | 1e+05 | 2.4e+05 | 340 x 1 x 294 | 0.06 | 1.34e+03 | 1.21e+03 | 26.8 | 95.9 | 0.99 | compute | 211 |
| B central | ours | strong | 1e+03 | 2e+06 | 1 x 2 x 500 | 0.17 | 1.85e+03 | 916 | 6.47 | 924 | 1.00 | bandwidth | 51.5 |
| B central | ours | strong | 1e+04 | 2e+05 | 1 x 12 x 833 | 0.66 | 274 | 80.3 | 10.8 | 183 | 0.67 | bandwidth | 76.3 |
| B central | ours | strong | 1e+05 | 2e+04 | 1 x 50 x 2000 | 2.48 | 78.4 | 6.2 | 25.9 | 46.3 | 0.24 | bandwidth | 219 |
| B central | ours | weak | 1e+03 | 4.8e+05 | 1 x 4 x 250 | 0.25 | 494 | 220 | 3.39 | 271 | 1.00 | bandwidth | 57.4 |
| B central | ours | weak | 1e+04 | 4.8e+05 | 1 x 9 x 1111 | 0.51 | 614 | 220 | 14.3 | 380 | 0.81 | bandwidth | 71.3 |
| B central | ours | weak | 1e+05 | 4.8e+05 | 1 x 20 x 5000 | 1.02 | 856 | 220 | 63 | 573 | 0.58 | bandwidth | 99.4 |
| C + Bruck/auto a2a | openfoam | strong | 1e+03 | 1e+06 | 38 x 1 x 26 | 0.03 | 5.27e+03 | 5.06e+03 | 18.1 | 195 | 1.00 | compute | 200 |
| C + Bruck/auto a2a | openfoam | strong | 1e+04 | 1e+05 | 110 x 1 x 91 | 0.09 | 483 | 398 | 22.7 | 61.8 | 1.09 | compute | 183 |
| C + Bruck/auto a2a | openfoam | strong | 1e+05 | 1e+04 | 259 x 2 x 193 | 0.24 | 70.9 | 27.6 | 26.8 | 16.6 | 0.74 | compute | 269 |
| C + Bruck/auto a2a | openfoam | weak | 1e+03 | 2.4e+05 | 34 x 1 x 29 | 0.06 | 1.33e+03 | 1.21e+03 | 18.1 | 95.9 | 1.00 | compute | 210 |
| C + Bruck/auto a2a | openfoam | weak | 1e+04 | 2.4e+05 | 112 x 1 x 89 | 0.06 | 1.33e+03 | 1.21e+03 | 23 | 95.7 | 1.00 | compute | 211 |
| C + Bruck/auto a2a | openfoam | weak | 1e+05 | 2.4e+05 | 340 x 1 x 294 | 0.06 | 1.34e+03 | 1.21e+03 | 26.8 | 95.9 | 0.99 | compute | 211 |
| C + Bruck/auto a2a | ours | strong | 1e+03 | 2e+06 | 1 x 2 x 500 | 0.17 | 1.85e+03 | 916 | 6.47 | 924 | 1.00 | bandwidth | 51.5 |
| C + Bruck/auto a2a | ours | strong | 1e+04 | 2e+05 | 1 x 12 x 833 | 0.66 | 274 | 80.3 | 10.8 | 183 | 0.67 | bandwidth | 76.3 |
| C + Bruck/auto a2a | ours | strong | 1e+05 | 2e+04 | 1 x 35 x 2857 | 2.10 | 68.3 | 6.2 | 0.923 | 61.2 | 0.27 | bandwidth | 190 |
| C + Bruck/auto a2a | ours | weak | 1e+03 | 4.8e+05 | 1 x 4 x 250 | 0.25 | 494 | 220 | 3.39 | 271 | 1.00 | bandwidth | 57.4 |
| C + Bruck/auto a2a | ours | weak | 1e+04 | 4.8e+05 | 1 x 9 x 1111 | 0.51 | 614 | 220 | 14.3 | 380 | 0.81 | bandwidth | 71.3 |
| C + Bruck/auto a2a | ours | weak | 1e+05 | 4.8e+05 | 1 x 20 x 5000 | 1.02 | 856 | 220 | 63 | 573 | 0.58 | bandwidth | 99.4 |
| D + OF growth | openfoam | strong | 1e+03 | 1e+06 | 38 x 1 x 26 | 0.03 | 5.28e+03 | 5.06e+03 | 25.8 | 195 | 1.00 | compute | 200 |
| D + OF growth | openfoam | strong | 1e+04 | 1e+05 | 110 x 1 x 91 | 0.09 | 492 | 398 | 31.6 | 61.8 | 1.07 | compute | 187 |
| D + OF growth | openfoam | strong | 1e+05 | 1e+04 | 259 x 2 x 193 | 0.24 | 83 | 27.6 | 38.8 | 16.6 | 0.64 | latency | 315 |
| D + OF growth | openfoam | weak | 1e+03 | 2.4e+05 | 34 x 1 x 29 | 0.06 | 1.33e+03 | 1.21e+03 | 25.4 | 95.9 | 1.00 | compute | 211 |
| D + OF growth | openfoam | weak | 1e+04 | 2.4e+05 | 112 x 1 x 89 | 0.06 | 1.34e+03 | 1.21e+03 | 32 | 95.7 | 1.00 | compute | 212 |
| D + OF growth | openfoam | weak | 1e+05 | 2.4e+05 | 340 x 1 x 294 | 0.06 | 1.35e+03 | 1.21e+03 | 37.6 | 95.9 | 0.99 | compute | 213 |
| D + OF growth | ours | strong | 1e+03 | 2e+06 | 1 x 2 x 500 | 0.17 | 1.85e+03 | 916 | 6.47 | 924 | 1.00 | bandwidth | 51.5 |
| D + OF growth | ours | strong | 1e+04 | 2e+05 | 1 x 12 x 833 | 0.66 | 274 | 80.3 | 10.8 | 183 | 0.67 | bandwidth | 76.3 |
| D + OF growth | ours | strong | 1e+05 | 2e+04 | 1 x 35 x 2857 | 2.10 | 68.3 | 6.2 | 0.923 | 61.2 | 0.27 | bandwidth | 190 |
| D + OF growth | ours | weak | 1e+03 | 4.8e+05 | 1 x 4 x 250 | 0.25 | 494 | 220 | 3.39 | 271 | 1.00 | bandwidth | 57.4 |
| D + OF growth | ours | weak | 1e+04 | 4.8e+05 | 1 x 9 x 1111 | 0.51 | 614 | 220 | 14.3 | 380 | 0.81 | bandwidth | 71.3 |
| D + OF growth | ours | weak | 1e+05 | 4.8e+05 | 1 x 20 x 5000 | 1.02 | 856 | 220 | 63 | 573 | 0.58 | bandwidth | 99.4 |
| E what-if: ours on 3D blocks | ours | strong | 1e+03 | 2e+06 | 16 x 1 x 62 | 0.02 | 1.7e+03 | 916 | 12.9 | 769 | 1.00 | compute | 47.3 |
| E what-if: ours on 3D blocks | ours | strong | 1e+04 | 2e+05 | 31 x 5 x 65 | 0.19 | 237 | 80.3 | 25.7 | 131 | 0.72 | bandwidth | 65.9 |
| E what-if: ours on 3D blocks | ours | strong | 1e+05 | 2e+04 | 38 x 20 x 132 | 0.81 | 48.6 | 6.2 | 1.28 | 41.1 | 0.35 | bandwidth | 135 |
| E what-if: ours on 3D blocks | ours | weak | 1e+03 | 4.8e+05 | 23 x 1 x 43 | 0.04 | 430 | 220 | 13 | 197 | 1.00 | compute | 50 |
| E what-if: ours on 3D blocks | ours | weak | 1e+04 | 4.8e+05 | 46 x 2 x 109 | 0.07 | 533 | 220 | 63.3 | 250 | 0.81 | bandwidth | 61.9 |
| E what-if: ours on 3D blocks | ours | weak | 1e+05 | 4.8e+05 | 58 x 10 x 172 | 0.37 | 725 | 220 | 126 | 379 | 0.59 | bandwidth | 84.2 |

## Network balance (no network assumption): bytes sent per rank per step vs compute time

Required bandwidth per rank = bytes per step / compute time per step: the injection bandwidth at which communication time equals compute time (no overlap). Spec network: 260 MB/s per rank.

| variant | code | kind | p | bytes/cell/step (halo + a2a) | compute ns/cell/step | required MB/s per rank |
|---|---|---|---|---|---|---|
| B central | openfoam | strong | 1e+03 | 51 + 0 | 5055 | 10 |
| B central | openfoam | strong | 1e+04 | 161 + 0 | 3980 | 40 |
| B central | openfoam | strong | 1e+05 | 432 + 0 | 2759 | 156 |
| B central | openfoam | weak | 1e+03 | 104 + 0 | 5055 | 21 |
| B central | openfoam | weak | 1e+04 | 104 + 0 | 5055 | 21 |
| B central | openfoam | weak | 1e+05 | 104 + 0 | 5055 | 21 |
| B central | ours | strong | 1e+03 | 48 + 72 | 458 | 263 |
| B central | ours | strong | 1e+04 | 146 + 92 | 401 | 593 |
| B central | ours | strong | 1e+05 | 508 + 95 | 310 | 1947 |
| B central | ours | weak | 1e+03 | 63 + 84 | 458 | 321 |
| B central | ours | weak | 1e+04 | 115 + 91 | 458 | 449 |
| B central | ours | weak | 1e+05 | 217 + 94 | 458 | 679 |
| E what-if: ours on 3D blocks | ours | strong | 1e+03 | 7 + 93 | 458 | 219 |
| E what-if: ours on 3D blocks | ours | strong | 1e+04 | 37 + 133 | 401 | 424 |
| E what-if: ours on 3D blocks | ours | strong | 1e+05 | 148 + 387 | 310 | 1729 |
| E what-if: ours on 3D blocks | ours | weak | 1e+03 | 13 + 94 | 458 | 234 |
| E what-if: ours on 3D blocks | ours | weak | 1e+04 | 16 + 119 | 458 | 296 |
| E what-if: ours on 3D blocks | ours | weak | 1e+05 | 67 + 138 | 458 | 449 |

## Sensitivity at 1e5 ranks: efficiency (relative to 1e3) over the network range

alpha_p2p 1/2/5 us, alpha_coll 3/10/30 us per log2 stage, node bandwidth 12.5/25 GB/s, ranks per node 48/128.

| variant | code | kind | min eff | max eff | at spec | min T_step ms | max T_step ms | dominant (spec) |
|---|---|---|---|---|---|---|---|---|
| B central | openfoam | strong | 0.20 | 0.87 | 0.74 | 59.1 | 287 | compute |
| B central | openfoam | weak | 0.94 | 0.99 | 0.99 | 1.29e+03 | 1.69e+03 | compute |
| B central | ours | strong | 0.15 | 0.33 | 0.24 | 42.4 | 196 | bandwidth |
| B central | ours | weak | 0.50 | 0.66 | 0.58 | 538 | 1.91e+03 | bandwidth |
| C + Bruck/auto a2a | openfoam | strong | 0.20 | 0.87 | 0.74 | 59.1 | 287 | compute |
| C + Bruck/auto a2a | openfoam | weak | 0.94 | 0.99 | 0.99 | 1.29e+03 | 1.69e+03 | compute |
| C + Bruck/auto a2a | ours | strong | 0.20 | 0.37 | 0.27 | 37.3 | 173 | bandwidth |
| C + Bruck/auto a2a | ours | weak | 0.50 | 0.66 | 0.58 | 538 | 1.91e+03 | bandwidth |
| D + OF growth | openfoam | strong | 0.16 | 0.76 | 0.64 | 67.7 | 355 | latency |
| D + OF growth | openfoam | weak | 0.92 | 0.99 | 0.99 | 1.29e+03 | 1.76e+03 | compute |
| D + OF growth | ours | strong | 0.20 | 0.37 | 0.27 | 37.3 | 173 | bandwidth |
| D + OF growth | ours | weak | 0.50 | 0.66 | 0.58 | 538 | 1.91e+03 | bandwidth |
| E what-if: ours on 3D blocks | ours | strong | 0.25 | 0.48 | 0.35 | 27.5 | 121 | bandwidth |
| E what-if: ours on 3D blocks | ours | weak | 0.50 | 0.69 | 0.59 | 473 | 1.55e+03 | bandwidth |
