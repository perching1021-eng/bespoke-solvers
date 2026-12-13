| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| cells per rank (ours) | strong | 1,600,000 | 533,333 | 160,000 | 53,333 | 16,000 | 5,333 | 1,600 |
| v9 calibration point used | strong | b96 | b96 | b64 | b32 | b16 | b12 | b8 |
| **v9: 40x50x48, Ny-50 blocks, dt 0.2839** | strong | **12.52c** | **11.12c** | **7.06c** | **6.28b** | **4.38b** | **4.32l** | **4.77l** |
| v8c as published (60x76x90) | strong | 1.41 | 1.37 | 1.06 | 1.20 | 1.14 | 1.43 | 1.84 |
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | strong | 12.52 | 11.13 | 7.08 | 6.31 | 4.42 | 4.38 | 4.86 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | strong | 12.52 | 11.14 | 7.09 | 6.34 | 4.45 | 4.43 | 4.93 |
| sens.: exposure 1.224 (largest single stock round, v8b) | strong | 12.50 | 11.09 | 7.01 | 6.18 | 4.26 | 4.15 | 4.54 |
| sens.: exposure 2.0 (stress) | strong | 12.39 | 10.84 | 6.59 | 5.44 | 3.45 | 3.07 | 3.15 |
| cells per rank (ours) | weak | 384,000 | 384,000 | 384,000 | 384,000 | 384,000 | 384,000 | 384,000 |
| v9 calibration point used | weak | x22 | x22 | x22 | x22 | x22 | x22 | x22 |
| **v9: 40x50x48, Ny-50 blocks, dt 0.2839** | weak | **10.69c** | **10.70c** | **10.67c** | **10.67c** | **10.64c** | **10.63c** | **10.63c** |
| v8c as published (60x76x90) | weak | 1.36 | 1.36 | 1.36 | 1.36 | 1.37 | 1.37 | 1.37 |
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | weak | 10.70 | 10.71 | 10.68 | 10.69 | 10.66 | 10.65 | 10.64 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | weak | 10.71 | 10.72 | 10.69 | 10.70 | 10.67 | 10.66 | 10.66 |
| sens.: exposure 1.224 (largest single stock round, v8b) | weak | 10.65 | 10.66 | 10.63 | 10.63 | 10.60 | 10.58 | 10.58 |
| sens.: exposure 2.0 (stress) | weak | 10.35 | 10.35 | 10.29 | 10.29 | 10.23 | 10.19 | 10.18 |
| sens.: FULL calibration (b96 kept), weak k forced to 4 boxes per rank | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 |

Decision B (Aniruddh, 13 Dec; ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85, on both networks, weak and strong.

| network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injection | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 | 4.77 | PASS | 1.09 | PASS | PASS |
| injection | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 | 10.63 | PASS | 1.00 | PASS | PASS |
| bisection | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 | 4.77 | PASS | 1.09 | PASS | PASS |
| bisection | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 | 10.63 | PASS | 1.00 | PASS | PASS |

Bisection rows identical to injection rows: True. ADR-0009 amendment 3's caveat: the bisection model charges only all-to-all traffic, so for a halo-only code (ours on the multigrid route, and pimpleFoam) it is not independent evidence.
For information only (outside the rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong 0.91, weak 1.00.

(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED, network ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)
c_cell [ns per cell per step, compute only], v9 blocks (Ny 50): b8 (3,200/rank) 232.2, b12 (7,200/rank) 206.9, b16 (12,800/rank) 191.8, b32 (51,200/rank) 172.1, b36 (64,800/rank) 176.2, b48 (115,200/rank) 188.7, b64 (204,800/rank) 208.3, b96 (460,800/rank) 228.9, x22 (384,000/rank) 227.2
spans (chosen, v9_span.py): strong 1.000, 1.000, 1.001, 1.002, 1.004, 1.017, 1.087; weak 1.000, 1.000, 1.000, 1.000, 1.000, 1.000, 1.000
ours latency exposure 1.137 primary (v8b, 60x76x90; the larger stock value); measured on 40x50x48: see the sensitivity row; pimpleFoam unchanged (calibration, dt 0.2)
