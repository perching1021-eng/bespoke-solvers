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
| v9 (as published) | strong | 12.84c | 11.52c | 7.53c | 6.93b | 5.04b | 4.94l | 5.50l |
| v10 base: recalibrated, H as v9 (8) | strong | 12.78c | 11.47c | 7.47c | 6.93b | 5.02b | 4.93l | 5.50l |
| **v10 base** (main: A-039 s1, exact split) | strong | **13.02c** | **11.82c** | **7.82c** | **7.39b** | **5.38b** | **5.32l** | **5.91l** |
| base, model as is: H from sends | strong | 12.98c | 11.76c | 7.77c | 7.32b | 5.34b | 5.28l | 5.89l |
| base, model as is: H from bytes | strong | 13.02c | 11.82c | 7.84c | 7.42b | 5.42b | 5.37l | 5.98l |
| option A-042 (exact split) | strong | 13.02c | 11.82c | 7.82c | 7.41b | 5.45b | 5.41l | 6.06l |
| option A-041 (exact split) | strong | 12.70c | 11.47c | 7.54c | 7.18b | 5.36b | 5.55l | 6.43l |
| option A-041, model as is: H from sends | strong | 13.32c | 12.35c | 8.40c | 8.25b | 6.07b | 6.18l | 6.93l |
| option A-041, model as is: H from bytes | strong | 12.67c | 11.38c | 7.37c | 6.84b | 4.90b | 4.86l | 5.45l |
| v9 published (check) | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 |
| v9 (as published) | weak | 11.23c | 11.22c | 11.19c | 11.19c | 11.15c | 11.11c | 11.08c |
| v10 base: recalibrated, H as v9 (8) | weak | 11.17c | 11.16c | 11.13c | 11.13c | 11.09c | 11.06c | 11.03c |
| **v10 base** (main: A-039 s1, exact split) | weak | **11.55c** | **11.53c** | **11.50c** | **11.51c** | **11.47c** | **11.44c** | **11.41c** |
| base, model as is: H from sends | weak | 11.48c | 11.47c | 11.44c | 11.44c | 11.41c | 11.37c | 11.35c |
| base, model as is: H from bytes | weak | 11.55c | 11.54c | 11.51c | 11.52c | 11.48c | 11.45c | 11.42c |
| option A-042 (exact split) | weak | 11.55c | 11.54c | 11.51c | 11.52c | 11.48c | 11.45c | 11.42c |
| option A-041 (exact split) | weak | 11.18c | 11.17c | 11.16c | 11.16c | 11.13c | 11.12c | 11.10c |
| option A-041, model as is: H from sends | weak | 12.13c | 12.12c | 12.09c | 12.10c | 12.07c | 12.04c | 12.02c |
| option A-041, model as is: H from bytes | weak | 11.07c | 11.06c | 11.03c | 11.03c | 10.99c | 10.96c | 10.93c |
| v9 published (check) | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 |

## Sensitivity of the v10 base (as v9)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | strong | 13.03 | 11.83 | 7.84 | 7.43 | 5.43 | 5.40 | 6.02 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | strong | 13.03 | 11.83 | 7.85 | 7.46 | 5.48 | 5.46 | 6.11 |
| sens.: exposure 1.224 (largest single stock round, v8b) | strong | 13.01 | 11.79 | 7.77 | 7.28 | 5.24 | 5.11 | 5.61 |
| sens.: exposure 2.0 (stress) | strong | 12.92 | 11.55 | 7.34 | 6.43 | 4.21 | 3.77 | 3.86 |
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | weak | 11.56 | 11.54 | 11.52 | 11.52 | 11.48 | 11.45 | 11.43 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | weak | 11.56 | 11.55 | 11.53 | 11.53 | 11.50 | 11.46 | 11.44 |
| sens.: exposure 1.224 (largest single stock round, v8b) | weak | 11.52 | 11.50 | 11.47 | 11.47 | 11.43 | 11.39 | 11.36 |
| sens.: exposure 2.0 (stress) | weak | 11.26 | 11.22 | 11.15 | 11.15 | 11.08 | 11.00 | 10.95 |
For information (outside decision B's rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong 0.92, weak 0.99; strong R(1e6) = 3.86.

## Decision B for the v10 base (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85

| network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injection | strong | 13.02 | 11.82 | 7.82 | 7.39 | 5.38 | 5.32 | 5.91 | 5.91 | PASS | 1.10 | PASS | PASS |
| injection | weak | 11.55 | 11.53 | 11.50 | 11.51 | 11.47 | 11.44 | 11.41 | 11.41 | PASS | 0.99 | PASS | PASS |
| bisection | strong | 13.02 | 11.82 | 7.82 | 7.39 | 5.38 | 5.32 | 5.91 | 5.91 | PASS | 1.10 | PASS | PASS |
| bisection | weak | 11.55 | 11.53 | 11.50 | 11.51 | 11.47 | 11.44 | 11.41 | 11.41 | PASS | 0.99 | PASS | PASS |

## Weak p = 1e3, parts per step (ms)

| | ours v9 | ours v10 base | pimpleFoam |
|---|---|---|---|
| compute | 87.2 | 87.9 | 937.3 |
| latency | 4.7 | 4.3 | 17.8 |
| bandwidth (network ASSUMED) | 40.9 | 37.0 | 96.1 |
| total | 132.9 | 129.2 | 1051.3 |

Compute-only ratio (weak, 1e3): v10 base 15.13; v9 15.25.
c_cell [ns per cell per step], strong set: base: b8 237.6, b12 210.6, b16 195.8, b32 172.2, b36 176.4, b48 193.6, b64 211.5, b96 230.3, x22 229.0; a042: b8 235.1, b12 210.7, b16 194.7, b32 173.8, b36 177.3, b48 193.2, b64 212.5, b96 230.3, x22 229.1; a041: b8 289.0, b12 243.0, b16 219.8, b32 179.9, b36 183.5, b48 200.6, b64 216.9, b96 232.8, x22 232.1; v9: b8 232.2, b12 206.9, b16 191.8, b32 172.1, b36 176.2, b48 188.7, b64 208.3, b96 228.9, x22 227.2
collectives per step (k0, mpicount): base: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; a042: b8 22.0, b12 22.0, b16 22.0, b32 22.0, b36 22.0, b48 22.0, b64 22.0, b96 22.0, x22 16.0; a041: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; v9: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0
v9 reproduced by this script with v9's calibration and H 8: max relative difference 1.5e-01.
(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 primary as v9; pimpleFoam unchanged)
