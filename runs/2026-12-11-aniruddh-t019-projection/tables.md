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

openfoam: bytes per face cell per step 1798; messages per neighbour per step 701; collectives fit k0 = 279 + 6.90 log2 N
  - stock: halo bytes measured 4604 kB, geometric model 4676 kB (+1.6 %)
  - x4: halo bytes measured 11506 kB, geometric model 11510 kB (+0.0 %)
  - x16: halo bytes measured 31728 kB, geometric model 31652 kB (-0.2 %)

ours: halo bytes and messages from the code (ours_halo); messages per neighbour per step 10; collectives fit k0 = 4 + 0.00 log2 N; all-to-all bytes factor f = 1.000
  - stock: messages measured 50.0, model 50.0 (incl. 20 to itself); bytes to itself 264 kB of 853 kB
  - stock: halo bytes measured 853 kB, geometric model 853 kB (-0.0 %)
  - x4: messages measured 50.0, model 50.0 (incl. 20 to itself); bytes to itself 528 kB of 2121 kB
  - x4: halo bytes measured 2121 kB, geometric model 2121 kB (+0.0 %)
  - x16: messages measured 50.0, model 50.0 (incl. 20 to itself); bytes to itself 1056 kB of 5922 kB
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
| B central | ours | strong | 1e+03 | 2e+06 | 1 x 1 x 1000 | 0.26 | 1.65e+03 | 916 | 12.6 | 724 | 1.00 | compute | 46.1 |
| B central | ours | strong | 1e+04 | 2e+05 | 1 x 9 x 1111 | 0.61 | 252 | 80.3 | 14.2 | 158 | 0.65 | bandwidth | 70.4 |
| B central | ours | strong | 1e+05 | 2e+04 | 1 x 50 x 2000 | 2.48 | 79.2 | 6.2 | 25.9 | 47.1 | 0.21 | bandwidth | 221 |
| B central | ours | weak | 1e+03 | 4.8e+05 | 1 x 3 x 333 | 0.26 | 458 | 220 | 4.37 | 233 | 1.00 | bandwidth | 53.1 |
| B central | ours | weak | 1e+04 | 4.8e+05 | 1 x 7 x 1429 | 0.48 | 567 | 220 | 18.1 | 329 | 0.81 | bandwidth | 65.9 |
| B central | ours | weak | 1e+05 | 4.8e+05 | 1 x 14 x 7143 | 0.90 | 802 | 220 | 89.6 | 493 | 0.57 | bandwidth | 93.1 |
| C + Bruck/auto a2a | openfoam | strong | 1e+03 | 1e+06 | 38 x 1 x 26 | 0.03 | 5.27e+03 | 5.06e+03 | 18.1 | 195 | 1.00 | compute | 200 |
| C + Bruck/auto a2a | openfoam | strong | 1e+04 | 1e+05 | 110 x 1 x 91 | 0.09 | 483 | 398 | 22.7 | 61.8 | 1.09 | compute | 183 |
| C + Bruck/auto a2a | openfoam | strong | 1e+05 | 1e+04 | 259 x 2 x 193 | 0.24 | 70.9 | 27.6 | 26.8 | 16.6 | 0.74 | compute | 269 |
| C + Bruck/auto a2a | openfoam | weak | 1e+03 | 2.4e+05 | 34 x 1 x 29 | 0.06 | 1.33e+03 | 1.21e+03 | 18.1 | 95.9 | 1.00 | compute | 210 |
| C + Bruck/auto a2a | openfoam | weak | 1e+04 | 2.4e+05 | 112 x 1 x 89 | 0.06 | 1.33e+03 | 1.21e+03 | 23 | 95.7 | 1.00 | compute | 211 |
| C + Bruck/auto a2a | openfoam | weak | 1e+05 | 2.4e+05 | 340 x 1 x 294 | 0.06 | 1.34e+03 | 1.21e+03 | 26.8 | 95.9 | 0.99 | compute | 211 |
| C + Bruck/auto a2a | ours | strong | 1e+03 | 2e+06 | 1 x 1 x 1000 | 0.26 | 1.65e+03 | 916 | 12.6 | 724 | 1.00 | compute | 46.1 |
| C + Bruck/auto a2a | ours | strong | 1e+04 | 2e+05 | 1 x 9 x 1111 | 0.61 | 252 | 80.3 | 14.2 | 158 | 0.65 | bandwidth | 70.4 |
| C + Bruck/auto a2a | ours | strong | 1e+05 | 2e+04 | 1 x 30 x 3333 | 2.02 | 65.8 | 6.2 | 0.806 | 58.8 | 0.25 | bandwidth | 183 |
| C + Bruck/auto a2a | ours | weak | 1e+03 | 4.8e+05 | 1 x 3 x 333 | 0.26 | 458 | 220 | 4.37 | 233 | 1.00 | bandwidth | 53.1 |
| C + Bruck/auto a2a | ours | weak | 1e+04 | 4.8e+05 | 1 x 7 x 1429 | 0.48 | 567 | 220 | 18.1 | 329 | 0.81 | bandwidth | 65.9 |
| C + Bruck/auto a2a | ours | weak | 1e+05 | 4.8e+05 | 1 x 14 x 7143 | 0.90 | 802 | 220 | 89.6 | 493 | 0.57 | bandwidth | 93.1 |
| D + OF growth | openfoam | strong | 1e+03 | 1e+06 | 38 x 1 x 26 | 0.03 | 5.28e+03 | 5.06e+03 | 25.8 | 195 | 1.00 | compute | 200 |
| D + OF growth | openfoam | strong | 1e+04 | 1e+05 | 110 x 1 x 91 | 0.09 | 492 | 398 | 31.6 | 61.8 | 1.07 | compute | 187 |
| D + OF growth | openfoam | strong | 1e+05 | 1e+04 | 259 x 2 x 193 | 0.24 | 83 | 27.6 | 38.8 | 16.6 | 0.64 | latency | 315 |
| D + OF growth | openfoam | weak | 1e+03 | 2.4e+05 | 34 x 1 x 29 | 0.06 | 1.33e+03 | 1.21e+03 | 25.4 | 95.9 | 1.00 | compute | 211 |
| D + OF growth | openfoam | weak | 1e+04 | 2.4e+05 | 112 x 1 x 89 | 0.06 | 1.34e+03 | 1.21e+03 | 32 | 95.7 | 1.00 | compute | 212 |
| D + OF growth | openfoam | weak | 1e+05 | 2.4e+05 | 340 x 1 x 294 | 0.06 | 1.35e+03 | 1.21e+03 | 37.6 | 95.9 | 0.99 | compute | 213 |
| D + OF growth | ours | strong | 1e+03 | 2e+06 | 1 x 1 x 1000 | 0.26 | 1.65e+03 | 916 | 12.6 | 724 | 1.00 | compute | 46.1 |
| D + OF growth | ours | strong | 1e+04 | 2e+05 | 1 x 9 x 1111 | 0.61 | 252 | 80.3 | 14.2 | 158 | 0.65 | bandwidth | 70.4 |
| D + OF growth | ours | strong | 1e+05 | 2e+04 | 1 x 30 x 3333 | 2.02 | 65.8 | 6.2 | 0.806 | 58.8 | 0.25 | bandwidth | 183 |
| D + OF growth | ours | weak | 1e+03 | 4.8e+05 | 1 x 3 x 333 | 0.26 | 458 | 220 | 4.37 | 233 | 1.00 | bandwidth | 53.1 |
| D + OF growth | ours | weak | 1e+04 | 4.8e+05 | 1 x 7 x 1429 | 0.48 | 567 | 220 | 18.1 | 329 | 0.81 | bandwidth | 65.9 |
| D + OF growth | ours | weak | 1e+05 | 4.8e+05 | 1 x 14 x 7143 | 0.90 | 802 | 220 | 89.6 | 493 | 0.57 | bandwidth | 93.1 |
| E what-if: ours on 3D blocks | ours | strong | 1e+03 | 2e+06 | 1 x 1 x 1000 | 0.26 | 1.65e+03 | 916 | 12.6 | 724 | 1.00 | compute | 46.1 |
| E what-if: ours on 3D blocks | ours | strong | 1e+04 | 2e+05 | 31 x 4 x 81 | 0.15 | 233 | 80.3 | 31.9 | 121 | 0.71 | bandwidth | 65 |
| E what-if: ours on 3D blocks | ours | strong | 1e+05 | 2e+04 | 31 x 20 x 161 | 0.81 | 48.3 | 6.2 | 1.11 | 41 | 0.34 | bandwidth | 135 |
| E what-if: ours on 3D blocks | ours | weak | 1e+03 | 4.8e+05 | 19 x 1 x 53 | 0.04 | 419 | 220 | 12.9 | 186 | 1.00 | compute | 48.7 |
| E what-if: ours on 3D blocks | ours | weak | 1e+04 | 4.8e+05 | 46 x 2 x 109 | 0.07 | 525 | 220 | 63.3 | 242 | 0.80 | bandwidth | 61 |
| E what-if: ours on 3D blocks | ours | weak | 1e+05 | 4.8e+05 | 58 x 10 x 172 | 0.37 | 723 | 220 | 126 | 377 | 0.58 | bandwidth | 84 |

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
| B central | ours | strong | 1e+03 | 46 + 48 | 458 | 206 |
| B central | ours | strong | 1e+04 | 115 + 91 | 401 | 513 |
| B central | ours | strong | 1e+05 | 519 + 95 | 310 | 1981 |
| B central | ours | weak | 1e+03 | 47 + 80 | 458 | 276 |
| B central | ours | weak | 1e+04 | 89 + 89 | 458 | 390 |
| B central | ours | weak | 1e+05 | 175 + 93 | 458 | 583 |
| E what-if: ours on 3D blocks | ours | strong | 1e+03 | 46 + 48 | 458 | 206 |
| E what-if: ours on 3D blocks | ours | strong | 1e+04 | 27 + 130 | 401 | 393 |
| E what-if: ours on 3D blocks | ours | strong | 1e+05 | 147 + 387 | 310 | 1723 |
| E what-if: ours on 3D blocks | ours | weak | 1e+03 | 8 + 93 | 458 | 221 |
| E what-if: ours on 3D blocks | ours | weak | 1e+04 | 12 + 119 | 458 | 287 |
| E what-if: ours on 3D blocks | ours | weak | 1e+05 | 66 + 138 | 458 | 446 |

## Sensitivity at 1e5 ranks: efficiency (relative to 1e3) over the network range

alpha_p2p 1/2/5 us, alpha_coll 3/10/30 us per log2 stage, node bandwidth 12.5/25 GB/s, ranks per node 48/128.

| variant | code | kind | min eff | max eff | at spec | min T_step ms | max T_step ms | dominant (spec) |
|---|---|---|---|---|---|---|---|---|
| B central | openfoam | strong | 0.20 | 0.87 | 0.74 | 59.1 | 287 | compute |
| B central | openfoam | weak | 0.94 | 0.99 | 0.99 | 1.29e+03 | 1.69e+03 | compute |
| B central | ours | strong | 0.14 | 0.30 | 0.21 | 42.8 | 198 | bandwidth |
| B central | ours | weak | 0.49 | 0.66 | 0.57 | 511 | 1.76e+03 | bandwidth |
| C + Bruck/auto a2a | openfoam | strong | 0.20 | 0.87 | 0.74 | 59.1 | 287 | compute |
| C + Bruck/auto a2a | openfoam | weak | 0.94 | 0.99 | 0.99 | 1.29e+03 | 1.69e+03 | compute |
| C + Bruck/auto a2a | ours | strong | 0.17 | 0.36 | 0.25 | 36.1 | 167 | bandwidth |
| C + Bruck/auto a2a | ours | weak | 0.49 | 0.66 | 0.57 | 511 | 1.76e+03 | bandwidth |
| D + OF growth | openfoam | strong | 0.16 | 0.76 | 0.64 | 67.7 | 355 | latency |
| D + OF growth | openfoam | weak | 0.92 | 0.99 | 0.99 | 1.29e+03 | 1.76e+03 | compute |
| D + OF growth | ours | strong | 0.17 | 0.36 | 0.25 | 36.1 | 167 | bandwidth |
| D + OF growth | ours | weak | 0.49 | 0.66 | 0.57 | 511 | 1.76e+03 | bandwidth |
| E what-if: ours on 3D blocks | ours | strong | 0.24 | 0.47 | 0.34 | 27.3 | 120 | bandwidth |
| E what-if: ours on 3D blocks | ours | weak | 0.49 | 0.68 | 0.58 | 472 | 1.54e+03 | bandwidth |
