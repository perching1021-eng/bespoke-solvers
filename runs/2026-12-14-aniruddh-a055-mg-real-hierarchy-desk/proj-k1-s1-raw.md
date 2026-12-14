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
| v9 (as published) | strong | 12.81c | 11.43c | 7.38c | 6.41b | 4.58b | 4.05b | 4.14b |
| v10 base: recalibrated, H as v9 (8) | strong | 12.74c | 11.38c | 7.32c | 6.41b | 4.56b | 4.05b | 4.14b |
| **v10 base** (main: A-039 s1, exact split) | strong | **12.99c** | **11.74c** | **7.70c** | **6.90b** | **4.97b** | **4.48b** | **4.61b** |
| base, model as is: H from sends | strong | 12.95c | 11.68c | 7.63c | 6.82b | 4.91b | 4.42b | 4.54b |
| base, model as is: H from bytes | strong | 12.99c | 11.75c | 7.71c | 6.92b | 5.00b | 4.51b | 4.65b |
| option A-042 (exact split) | strong | 12.99c | 11.74c | 7.68c | 6.88b | 4.98b | 4.48b | 4.61b |
| option A-041 (exact split) | strong | 12.67c | 11.38c | 7.39c | 6.62b | 4.84b | 4.45b | 4.64b |
| option A-041, model as is: H from sends | strong | 13.31c | 12.31c | 8.32c | 7.87b | 5.80b | 5.49b | 5.79b |
| option A-041, model as is: H from bytes | strong | 12.63c | 11.29c | 7.22c | 6.32b | 4.47b | 4.00b | 4.10b |
| v9 published (check) | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 |
| v9 (as published) | weak | 11.11c | 11.07c | 11.01c | 10.98c | 10.92c | 10.86c | 10.80c |
| v10 base: recalibrated, H as v9 (8) | weak | 11.05c | 11.01c | 10.96c | 10.93c | 10.86c | 10.81c | 10.75c |
| **v10 base** (main: A-039 s1, exact split) | weak | **11.44c** | **11.40c** | **11.35c** | **11.33c** | **11.27c** | **11.21c** | **11.16c** |
| base, model as is: H from sends | weak | 11.37c | 11.34c | 11.28c | 11.26c | 11.20c | 11.15c | 11.09c |
| base, model as is: H from bytes | weak | 11.45c | 11.41c | 11.36c | 11.34c | 11.28c | 11.23c | 11.17c |
| option A-042 (exact split) | weak | 11.44c | 11.40c | 11.35c | 11.32c | 11.26c | 11.21c | 11.15c |
| option A-041 (exact split) | weak | 11.06c | 11.03c | 10.98c | 10.95c | 10.90c | 10.86c | 10.81c |
| option A-041, model as is: H from sends | weak | 12.05c | 12.03c | 11.99c | 11.97c | 11.92c | 11.88c | 11.84c |
| option A-041, model as is: H from bytes | weak | 10.95c | 10.91c | 10.86c | 10.83c | 10.77c | 10.71c | 10.65c |
| v9 published (check) | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 |

## Sensitivity of the v10 base (as v9)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | strong | 12.99 | 11.75 | 7.71 | 6.93 | 5.01 | 4.52 | 4.66 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | strong | 13.00 | 11.76 | 7.72 | 6.95 | 5.03 | 4.55 | 4.70 |
| sens.: exposure 1.224 (largest single stock round, v8b) | strong | 12.98 | 11.72 | 7.65 | 6.82 | 4.87 | 4.36 | 4.46 |
| sens.: exposure 2.0 (stress) | strong | 12.90 | 11.52 | 7.31 | 6.20 | 4.13 | 3.52 | 3.50 |
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | weak | 11.45 | 11.41 | 11.36 | 11.34 | 11.28 | 11.23 | 11.17 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | weak | 11.46 | 11.42 | 11.37 | 11.35 | 11.29 | 11.24 | 11.18 |
| sens.: exposure 1.224 (largest single stock round, v8b) | weak | 11.42 | 11.38 | 11.32 | 11.30 | 11.23 | 11.18 | 11.12 |
| sens.: exposure 2.0 (stress) | weak | 11.19 | 11.14 | 11.06 | 11.03 | 10.94 | 10.85 | 10.78 |
For information (outside decision B's rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong 0.85, weak 0.98; strong R(1e6) = 3.50.

## Decision B for the v10 base (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85

| network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injection | strong | 12.99 | 11.74 | 7.70 | 6.90 | 4.97 | 4.48 | 4.61 | 4.61 | PASS | 0.93 | PASS | PASS |
| injection | weak | 11.44 | 11.40 | 11.35 | 11.33 | 11.27 | 11.21 | 11.16 | 11.16 | PASS | 0.99 | PASS | PASS |
| bisection | strong | 12.99 | 11.74 | 7.70 | 6.90 | 4.97 | 4.48 | 4.61 | 4.61 | PASS | 0.93 | PASS | PASS |
| bisection | weak | 11.44 | 11.40 | 11.35 | 11.33 | 11.27 | 11.21 | 11.16 | 11.16 | PASS | 0.99 | PASS | PASS |

## Weak p = 1e3, parts per step (ms)

| | ours v9 | ours v10 base | pimpleFoam |
|---|---|---|---|
| compute | 87.2 | 87.9 | 937.3 |
| latency | 4.2 | 3.8 | 17.8 |
| bandwidth (network ASSUMED) | 42.9 | 38.7 | 96.1 |
| total | 134.3 | 130.4 | 1051.3 |

Compute-only ratio (weak, 1e3): v10 base 15.13; v9 15.25.
c_cell [ns per cell per step], strong set: base: b8 237.6, b12 210.6, b16 195.8, b32 172.2, b36 176.4, b48 193.6, b64 211.5, b96 230.3, x22 229.0; a042: b8 235.1, b12 210.7, b16 194.7, b32 173.8, b36 177.3, b48 193.2, b64 212.5, b96 230.3, x22 229.1; a041: b8 289.0, b12 243.0, b16 219.8, b32 179.9, b36 183.5, b48 200.6, b64 216.9, b96 232.8, x22 232.1; v9: b8 232.2, b12 206.9, b16 191.8, b32 172.1, b36 176.2, b48 188.7, b64 208.3, b96 228.9, x22 227.2
collectives per step (k0, mpicount): base: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; a042: b8 22.0, b12 22.0, b16 22.0, b32 22.0, b36 22.0, b48 22.0, b64 22.0, b96 22.0, x22 16.0; a041: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; v9: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0
v9 reproduced by this script with v9's calibration and H 8: max relative difference 1.3e-01.
(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 primary as v9; pimpleFoam unchanged)
