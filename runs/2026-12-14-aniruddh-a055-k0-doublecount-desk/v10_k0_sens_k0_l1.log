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
| v9 (as published) | strong | 12.49c | 11.07c | 6.97c | 6.12b | 4.19b | 4.19l | 4.42l |
| v10 base: recalibrated, H as v9 (8) | strong | 12.43c | 11.03c | 6.92c | 6.12b | 4.18b | 4.18l | 4.41l |
| **v10 base** (main: A-039 s1, exact split) | strong | **12.71c** | **11.40c** | **7.29c** | **6.57b** | **4.53b** | **4.55l** | **4.79l** |
| base, model as is: H from sends | strong | 12.66c | 11.34c | 7.23c | 6.50b | 4.49b | 4.51l | 4.77l |
| base, model as is: H from bytes | strong | 12.71c | 11.41c | 7.31c | 6.60b | 4.56b | 4.60l | 4.86l |
| option A-042 (exact split) | strong | 12.71c | 11.41c | 7.29c | 6.58b | 4.58b | 4.61l | 4.89l |
| option A-041 (exact split) | strong | 12.38c | 11.06c | 7.03c | 6.42b | 4.55b | 4.79l | 5.30l |
| option A-041, model as is: H from sends | strong | 13.08c | 12.02c | 7.94c | 7.48b | 5.26b | 5.41l | 5.78l |
| option A-041, model as is: H from bytes | strong | 12.32c | 10.94c | 6.83c | 6.04b | 4.10b | 4.13l | 4.38l |
| v9 published (check) | strong | 12.52 | 11.12 | 7.06 | 6.28 | 4.38 | 4.32 | 4.77 |
| v9 (as published) | weak | 10.65c | 10.63c | 10.60c | 10.61c | 10.58c | 10.56c | 10.53c |
| v10 base: recalibrated, H as v9 (8) | weak | 10.60c | 10.58c | 10.55c | 10.56c | 10.53c | 10.51c | 10.48c |
| **v10 base** (main: A-039 s1, exact split) | weak | **11.01c** | **10.99c** | **10.97c** | **10.97c** | **10.94c** | **10.93c** | **10.90c** |
| base, model as is: H from sends | weak | 10.94c | 10.92c | 10.90c | 10.90c | 10.87c | 10.86c | 10.83c |
| base, model as is: H from bytes | weak | 11.02c | 11.00c | 10.98c | 10.98c | 10.95c | 10.94c | 10.91c |
| option A-042 (exact split) | weak | 11.01c | 10.99c | 10.97c | 10.98c | 10.95c | 10.94c | 10.91c |
| option A-041 (exact split) | weak | 10.65c | 10.64c | 10.62c | 10.63c | 10.61c | 10.61c | 10.59c |
| option A-041, model as is: H from sends | weak | 11.69c | 11.67c | 11.65c | 11.66c | 11.63c | 11.63c | 11.60c |
| option A-041, model as is: H from bytes | weak | 10.51c | 10.48c | 10.46c | 10.47c | 10.43c | 10.42c | 10.39c |
| v9 published (check) | weak | 10.69 | 10.70 | 10.67 | 10.67 | 10.64 | 10.63 | 10.63 |

## Sensitivity of the v10 base (as v9)

| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | strong | 12.71 | 11.42 | 7.31 | 6.61 | 4.58 | 4.61 | 4.88 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | strong | 12.72 | 11.42 | 7.33 | 6.64 | 4.61 | 4.67 | 4.96 |
| sens.: exposure 1.224 (largest single stock round, v8b) | strong | 12.69 | 11.37 | 7.24 | 6.46 | 4.40 | 4.36 | 4.55 |
| sens.: exposure 2.0 (stress) | strong | 12.58 | 11.09 | 6.77 | 5.63 | 3.52 | 3.21 | 3.12 |
| sens.: exposure 1.108 (measured on 40x50x48, lab-2 job 355) | weak | 11.02 | 11.00 | 10.98 | 10.98 | 10.96 | 10.95 | 10.92 |
| sens.: exposure 1.084 (other machine's stock value, v8b) | weak | 11.03 | 11.01 | 10.99 | 11.00 | 10.97 | 10.96 | 10.93 |
| sens.: exposure 1.224 (largest single stock round, v8b) | weak | 10.98 | 10.95 | 10.92 | 10.93 | 10.89 | 10.88 | 10.85 |
| sens.: exposure 2.0 (stress) | weak | 10.67 | 10.61 | 10.56 | 10.55 | 10.50 | 10.46 | 10.40 |
For information (outside decision B's rule): under the exposure-2.0 stress row, R(1e6)/R(1e5) = strong 0.89, weak 0.99; strong R(1e6) = 3.12.

## Decision B for the v10 base (ADR-0009 amendment 3): (1) R(1e6) >= 1, (2) R(1e6)/R(1e5) >= 0.85

| network | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 | R(1e6) | (1) | R(1e6)/R(1e5) | (2) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| injection | strong | 12.71 | 11.40 | 7.29 | 6.57 | 4.53 | 4.55 | 4.79 | 4.79 | PASS | 1.06 | PASS | PASS |
| injection | weak | 11.01 | 10.99 | 10.97 | 10.97 | 10.94 | 10.93 | 10.90 | 10.90 | PASS | 1.00 | PASS | PASS |
| bisection | strong | 12.71 | 11.40 | 7.29 | 6.57 | 4.53 | 4.55 | 4.79 | 4.79 | PASS | 1.06 | PASS | PASS |
| bisection | weak | 11.01 | 10.99 | 10.97 | 10.97 | 10.94 | 10.93 | 10.90 | 10.90 | PASS | 1.00 | PASS | PASS |

## Weak p = 1e3, parts per step (ms)

| | ours v9 | ours v10 base | pimpleFoam |
|---|---|---|---|
| compute | 87.2 | 87.9 | 937.3 |
| latency | 6.3 | 5.8 | 17.8 |
| bandwidth (network ASSUMED) | 46.5 | 41.8 | 96.1 |
| total | 140.1 | 135.5 | 1051.3 |

Compute-only ratio (weak, 1e3): v10 base 15.13; v9 15.25.
c_cell [ns per cell per step], strong set: base: b8 237.6, b12 210.6, b16 195.8, b32 172.2, b36 176.4, b48 193.6, b64 211.5, b96 230.3, x22 229.0; a042: b8 235.1, b12 210.7, b16 194.7, b32 173.8, b36 177.3, b48 193.2, b64 212.5, b96 230.3, x22 229.1; a041: b8 289.0, b12 243.0, b16 219.8, b32 179.9, b36 183.5, b48 200.6, b64 216.9, b96 232.8, x22 232.1; v9: b8 232.2, b12 206.9, b16 191.8, b32 172.1, b36 176.2, b48 188.7, b64 208.3, b96 228.9, x22 227.2
collectives per step (k0, mpicount): base: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; a042: b8 22.0, b12 22.0, b16 22.0, b32 22.0, b36 22.0, b48 22.0, b64 22.0, b96 22.0, x22 16.0; a041: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0; v9: b8 25.0, b12 25.0, b16 25.0, b32 25.0, b36 25.0, b48 25.0, b64 25.0, b96 25.0, x22 19.0
v9 reproduced by this script with v9's calibration and H 8: max relative difference 7.5e-02.
(suffix: dominant term of ours, c compute, l latency, b bandwidth; exposure 1.137 primary as v9; pimpleFoam unchanged)
