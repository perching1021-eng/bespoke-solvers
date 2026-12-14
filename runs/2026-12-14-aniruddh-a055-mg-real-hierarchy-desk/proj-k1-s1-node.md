## Counts vs mpicount (np 4, 2x1x2, per rank per step; long - short; multigrid = measured p2p minus the non-MG halo plan)

| variant | block | sends | MG sends | MG bytes | collectives | MG sends / v9 | MG bytes / v9 |
|---|---|---|---|---|---|---|---|
| v9 (job 354, v7 binary) | b8 | 742.0 | 702.0 | 0.764 MB | 25.00 | 1.000 | 1.000 |
| v9 (job 354, v7 binary) | b32 | 1078.0 | 1038.0 | 2.848 MB | 25.00 | 1.000 | 1.000 |
| v9 (job 354, v7 binary) | b64 | 1246.0 | 1206.0 | 5.569 MB | 25.00 | 1.000 | 1.000 |
| v9 (job 354, v7 binary) | x22 | 1036.0 | 996.0 | 7.325 MB | 19.00 | 1.000 | 1.000 |
| base: main d5b3e50 | b8 | 670.0 | 630.0 | 0.668 MB | 25.00 | 0.897 | 0.874 |
| base: main d5b3e50 | b32 | 958.0 | 918.0 | 2.454 MB | 25.00 | 0.884 | 0.862 |
| base: main d5b3e50 | b64 | 1102.0 | 1062.0 | 4.787 MB | 25.00 | 0.881 | 0.860 |
| base: main d5b3e50 | x22 | 916.0 | 876.0 | 6.302 MB | 19.00 | 0.880 | 0.860 |
| option A-042 | b8 | 670.0 | 630.0 | 0.668 MB | 22.00 | 0.897 | 0.874 |
| option A-042 | b32 | 958.0 | 918.0 | 2.454 MB | 22.00 | 0.884 | 0.862 |
| option A-042 | b64 | 1102.0 | 1062.0 | 4.787 MB | 22.00 | 0.881 | 0.860 |
| option A-042 | x22 | 916.0 | 876.0 | 6.302 MB | 16.00 | 0.880 | 0.860 |
| option A-041 | b8 | 550.0 | 510.0 | 0.875 MB | 25.00 | 0.726 | 1.144 |
| option A-041 | b32 | 742.0 | 702.0 | 2.910 MB | 25.00 | 0.676 | 1.022 |
| option A-041 | b64 | 838.0 | 798.0 | 5.512 MB | 25.00 | 0.662 | 0.990 |
| option A-041 | x22 | 628.0 | 588.0 | 7.123 MB | 19.00 | 0.590 | 0.972 |

| variant | MG sends / v9 (median, range over 9 blocks) | MG bytes / v9 (median, range) | H msgs | H bytes |
|---|---|---|---|---|
| v9 (job 354, v7 binary) | 1.000 (1.000-1.000) | 1.000 (1.000-1.000) | 8.00 | 8.00 |
| base: main d5b3e50 | 0.890 (0.880-0.910) | 0.865 (0.860-0.888) | 7.12 | 6.92 |
| option A-042 | 0.890 (0.880-0.910) | 0.865 (0.860-0.888) | 7.12 | 6.92 |
| option A-041 | 0.640 (0.590-0.726) | 1.001 (0.971-1.144) | 5.12 | 8.01 |

## Projection: pimpleFoam / ours cost per unit simulated time (PROJECTED, network ASSUMED)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| v9 (as published) | strong | 12.86c | 11.58c | 7.65c | 7.19b | 5.42b | 5.55l | 6.50l |
| v10 base: recalibrated, H as v9 (8) | strong | 12.80c | 11.53c | 7.59c | 7.19b | 5.40b | 5.54l | 6.49l |
| **v10 base** (main: A-039 s1, exact split) | strong | **13.04c** | **11.88c** | **7.95c** | **7.68b** | **5.83b** | **6.03l** | **7.08l** |
| base, model as is: H from sends | strong | 13.00c | 11.82c | 7.89c | 7.61b | 5.78b | 5.98l | 7.04l |
| base, model as is: H from bytes | strong | 13.05c | 11.88c | 7.96c | 7.71b | 5.87b | 6.09l | 7.18l |
| option A-042 (exact split) | strong | 13.04c | 11.87c | 7.93c | 7.66b | 5.83b | 6.03l | 7.08l |
| option A-041 (exact split) | strong | 12.72c | 11.53c | 7.66c | 7.45b | 5.80b | 6.33b | 7.83l |
| option A-041, model as is: H from sends | strong | 13.35c | 12.42c | 8.54c | 8.61b | 6.64b | 7.16l | 8.58l |
| option A-041, model as is: H from bytes | strong | 12.68c | 11.44c | 7.48c | 7.08b | 5.27b | 5.45l | 6.42l |
| v9 published (check) | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 |
| v9 (as published) | weak | 11.27c | 11.27c | 11.24c | 11.25c | 11.22c | 11.19c | 11.17c |
| v10 base: recalibrated, H as v9 (8) | weak | 11.22c | 11.21c | 11.19c | 11.20c | 11.16c | 11.14c | 11.11c |
| **v10 base** (main: A-039 s1, exact split) | weak | **11.59c** | **11.59c** | **11.57c** | **11.57c** | **11.55c** | **11.52c** | **11.50c** |
| base, model as is: H from sends | weak | 11.53c | 11.52c | 11.50c | 11.51c | 11.48c | 11.46c | 11.43c |
| base, model as is: H from bytes | weak | 11.60c | 11.60c | 11.58c | 11.58c | 11.56c | 11.53c | 11.51c |
| option A-042 (exact split) | weak | 11.59c | 11.58c | 11.56c | 11.57c | 11.54c | 11.52c | 11.49c |
| option A-041 (exact split) | weak | 11.22c | 11.22c | 11.21c | 11.22c | 11.21c | 11.20c | 11.18c |
| option A-041, model as is: H from sends | weak | 12.18c | 12.18c | 12.16c | 12.17c | 12.15c | 12.14c | 12.12c |
| option A-041, model as is: H from bytes | weak | 11.11c | 11.11c | 11.08c | 11.09c | 11.06c | 11.04c | 11.01c |
| v9 published (check) | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 |

## Sensitivity of the v10 base (as v9)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | strong | 13.05 | 11.88 | 7.96 | 7.71 | 5.87 | 6.10 | 7.20 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | strong | 13.05 | 11.89 | 7.97 | 7.74 | 5.91 | 6.17 | 7.30 |
| sens.: exposure 1.224 (largest single stock round, v8b) | strong | 13.03 | 11.85 | 7.90 | 7.58 | 5.69 | 5.81 | 6.75 |
| sens.: exposure 2.0 (stress) | strong | 12.95 | 11.65 | 7.53 | 6.83 | 4.71 | 4.42 | 4.76 |
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | weak | 11.60 | 11.60 | 11.58 | 11.59 | 11.56 | 11.54 | 11.51 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | weak | 11.61 | 11.60 | 11.59 | 11.59 | 11.57 | 11.55 | 11.52 |
| sens.: exposure 1.224 (largest single stock round, v8b) | weak | 11.57 | 11.56 | 11.54 | 11.54 | 11.51 | 11.48 | 11.46 |
| sens.: exposure 2.0 (stress) | weak | 11.34 | 11.31 | 11.26 | 11.26 | 11.21 | 11.14 | 11.09 |
For information (outside decision B's rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong 1.01, weak 0.99; strong R(1e6) = 4.76.

## Decision B for the v10 base (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85

| network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injection | strong | 13.04 | 11.88 | 7.95 | 7.68 | 5.83 | 6.03 | 7.08 | 7.08 | PASS | 1.21 | PASS | PASS |
| injection | weak | 11.59 | 11.59 | 11.57 | 11.57 | 11.55 | 11.52 | 11.50 | 11.50 | PASS | 1.00 | PASS | PASS |
| bisection | strong | 13.04 | 11.88 | 7.95 | 7.68 | 5.83 | 6.03 | 7.08 | 7.08 | PASS | 1.21 | PASS | PASS |
| bisection | weak | 11.59 | 11.59 | 11.57 | 11.57 | 11.55 | 11.52 | 11.50 | 11.50 | PASS | 1.00 | PASS | PASS |

## Weak p = 1e3, parts per step (ms)

| | ours v9 | ours v10 base | pimpleFoam |
|---|---|---|---|
| compute | 87.2 | 87.9 | 937.3 |
| latency | 4.2 | 3.8 | 17.8 |
| bandwidth (network ASSUMED) | 40.9 | 37.0 | 96.1 |
| total | 132.4 | 128.7 | 1051.3 |

Compute-only ratio (weak, 1e3): v10 base 15.13; v9 15.25.
c_cell [ns per cell per step], strong set: base: b8 237.6, b12 210.6, b16 195.8, b32 172.2, b36 176.4, b48 193.6, b64 211.5, b96 230.3, x22 229.0; a042: b8 235.1, b12 210.7, b16 194.7, b32 173.8, b36 177.3, b48 193.2, b64 212.5, b96 230.3, x22 229.1; a041: b8 289.0, b12 243.0, b16 219.8, b32 179.9, b36 183.5, b48 200.6, b64 216.9, b96 232.8, x22 232.1; v9: b8 232.2, b12 206.9, b16 191.8, b32 172.1, b36 176.2, b48 188.7, b64 208.3, b96 228.9, x22 227.2
collectives per step (k0, mpicount): base: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; a042: b8 22.0, b12 22.0, b16 22.0, b32 22.0, b36 22.0, b48 22.0, b64 22.0, b96 22.0, x22 16.0; a041: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; v9: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0
v9 reproduced by this script with v9's calibration and H 8: max relative difference 3.6e-01.
(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 primary as v9; pimpleFoam unchanged)
