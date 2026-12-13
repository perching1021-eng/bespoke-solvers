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
| v9 (as published) | strong | 12.52c | 11.12c | 7.06c | 6.28b | 4.38b | 4.32l | 4.77l |
| v10 base: recalibrated, H as v9 (8) | strong | 12.46c | 11.08c | 7.01c | 6.28b | 4.37b | 4.31l | 4.77l |
| **v10 base** (main: A-039 s1, exact split) | strong | **12.73c** | **11.45c** | **7.38c** | **6.73b** | **4.72b** | **4.68l** | **5.17l** |
| base, model as is: H from sends | strong | 12.68c | 11.39c | 7.32c | 6.67b | 4.68b | 4.65l | 5.14l |
| base, model as is: H from bytes | strong | 12.73c | 11.46c | 7.39c | 6.76b | 4.76b | 4.73l | 5.23l |
| option A-042 (exact split) | strong | 12.73c | 11.46c | 7.38c | 6.75b | 4.77b | 4.75l | 5.28l |
| option A-041 (exact split) | strong | 12.39c | 11.10c | 7.09c | 6.53b | 4.68b | 4.90l | 5.63l |
| option A-041, model as is: H from sends | strong | 13.10c | 12.06c | 8.01c | 7.64b | 5.44b | 5.54l | 6.17l |
| option A-041, model as is: H from bytes | strong | 12.35c | 10.99c | 6.92c | 6.20b | 4.28b | 4.26l | 4.73l |
| v9 published (check) | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 |
| v9 (as published) | weak | 10.69c | 10.70c | 10.67c | 10.67c | 10.64c | 10.63c | 10.63c |
| v10 base: recalibrated, H as v9 (8) | weak | 10.63c | 10.64c | 10.62c | 10.62c | 10.59c | 10.58c | 10.58c |
| **v10 base** (main: A-039 s1, exact split) | weak | **11.04c** | **11.05c** | **11.03c** | **11.03c** | **11.00c** | **10.99c** | **10.99c** |
| base, model as is: H from sends | weak | 10.97c | 10.98c | 10.96c | 10.96c | 10.93c | 10.92c | 10.92c |
| base, model as is: H from bytes | weak | 11.05c | 11.06c | 11.04c | 11.04c | 11.01c | 11.00c | 11.00c |
| option A-042 (exact split) | weak | 11.05c | 11.06c | 11.03c | 11.04c | 11.01c | 11.00c | 11.00c |
| option A-041 (exact split) | weak | 10.67c | 10.68c | 10.67c | 10.67c | 10.65c | 10.65c | 10.65c |
| option A-041, model as is: H from sends | weak | 11.71c | 11.72c | 11.70c | 11.71c | 11.68c | 11.68c | 11.67c |
| option A-041, model as is: H from bytes | weak | 10.54c | 10.55c | 10.52c | 10.53c | 10.50c | 10.49c | 10.49c |
| v9 published (check) | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 |

## Sensitivity of the v10 base (as v9)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | strong | 12.73 | 11.46 | 7.39 | 6.77 | 4.77 | 4.75 | 5.26 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | strong | 12.74 | 11.47 | 7.41 | 6.80 | 4.80 | 4.80 | 5.34 |
| sens.: exposure 1.224 (largest single stock round, v8b) | strong | 12.72 | 11.43 | 7.33 | 6.63 | 4.60 | 4.50 | 4.91 |
| sens.: exposure 2.0 (stress) | strong | 12.61 | 11.18 | 6.90 | 5.84 | 3.73 | 3.33 | 3.40 |
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | weak | 11.05 | 11.06 | 11.04 | 11.05 | 11.02 | 11.01 | 11.01 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | weak | 11.06 | 11.07 | 11.05 | 11.06 | 11.03 | 11.02 | 11.02 |
| sens.: exposure 1.224 (largest single stock round, v8b) | weak | 11.01 | 11.02 | 10.99 | 10.99 | 10.96 | 10.95 | 10.94 |
| sens.: exposure 2.0 (stress) | weak | 10.72 | 10.72 | 10.66 | 10.66 | 10.60 | 10.56 | 10.55 |
For information (outside decision B's rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong 0.91, weak 1.00; strong R(1e6) = 3.40.

## Decision B for the v10 base (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85

| network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injection | strong | 12.73 | 11.45 | 7.38 | 6.73 | 4.72 | 4.68 | 5.17 | 5.17 | PASS | 1.09 | PASS | PASS |
| injection | weak | 11.04 | 11.05 | 11.03 | 11.03 | 11.00 | 10.99 | 10.99 | 10.99 | PASS | 1.00 | PASS | PASS |
| bisection | strong | 12.73 | 11.45 | 7.38 | 6.73 | 4.72 | 4.68 | 5.17 | 5.17 | PASS | 1.09 | PASS | PASS |
| bisection | weak | 11.04 | 11.05 | 11.03 | 11.03 | 11.00 | 10.99 | 10.99 | 10.99 | PASS | 1.00 | PASS | PASS |

## Weak p = 1e3, parts per step (ms)

| | ours v9 | ours v10 base | pimpleFoam |
|---|---|---|---|
| compute | 87.2 | 87.9 | 937.3 |
| latency | 5.9 | 5.4 | 17.8 |
| bandwidth (network ASSUMED) | 46.5 | 41.8 | 96.1 |
| total | 139.7 | 135.1 | 1051.3 |

Compute-only ratio (weak, 1e3): v10 base 15.13; v9 15.25.
c_cell [ns per cell per step], strong set: base: b8 237.6, b12 210.6, b16 195.8, b32 172.2, b36 176.4, b48 193.6, b64 211.5, b96 230.3, x22 229.0; a042: b8 235.1, b12 210.7, b16 194.7, b32 173.8, b36 177.3, b48 193.2, b64 212.5, b96 230.3, x22 229.1; a041: b8 289.0, b12 243.0, b16 219.8, b32 179.9, b36 183.5, b48 200.6, b64 216.9, b96 232.8, x22 232.1; v9: b8 232.2, b12 206.9, b16 191.8, b32 172.1, b36 176.2, b48 188.7, b64 208.3, b96 228.9, x22 227.2
collectives per step (k0, mpicount): base: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; a042: b8 22.0, b12 22.0, b16 22.0, b32 22.0, b36 22.0, b48 22.0, b64 22.0, b96 22.0, x22 16.0; a041: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; v9: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0
v9 reproduced by this script with v9's calibration and H 8: max relative difference 0.0e+00.
(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 primary as v9; pimpleFoam unchanged)
