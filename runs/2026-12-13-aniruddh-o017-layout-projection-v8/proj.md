| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| cells per rank (ours) | strong | 6,840,000 | 2,280,000 | 684,000 | 228,000 | 68,400 | 22,800 | 6,840 |
| cells per rank (ours) | weak | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 |
| v7 mixed, F from np 4/5 | strong | 1.25c | 1.22c | 0.94c | 0.98c | 1.03b | 1.30b | 1.70l |
| v8 mixed, F from np 4/5 | strong | 1.52c | 1.47c | 1.11c | 1.12c | 1.12b | 1.37b | 1.75l |
| v8 (exposure 0.843) mixed, F from np 4/5 | strong | 1.52c | 1.48c | 1.13c | 1.16c | 1.23b | 1.61b | 2.27b |
| v7 mixed, F from np 4/5 | weak | 1.20c | 1.22c | 1.22c | 1.22c | 1.23c | 1.23c | 1.23c |
| v8 mixed, F from np 4/5 | weak | 1.42c | 1.46c | 1.46c | 1.46c | 1.47c | 1.47c | 1.47c |
| v8 (exposure 0.843) mixed, F from np 4/5 | weak | 1.43c | 1.47c | 1.47c | 1.47c | 1.48c | 1.48c | 1.48c |
| v7 FP64, F from np 4/5 | strong | 1.07c | 1.06c | 0.86c | 0.91c | 1.01b | 1.29b | 1.70l |
| v8 FP64, F from np 4/5 | strong | 1.25c | 1.22c | 0.99c | 1.02c | 1.10b | 1.36b | 1.74l |
| v8 (exposure 0.843) FP64, F from np 4/5 | strong | 1.25c | 1.23c | 1.01c | 1.05c | 1.21b | 1.60b | 2.26b |
| v7 FP64, F from np 4/5 | weak | 1.03c | 1.06c | 1.06c | 1.06c | 1.06c | 1.07c | 1.07c |
| v8 FP64, F from np 4/5 | weak | 1.18c | 1.22c | 1.22c | 1.23c | 1.23c | 1.23c | 1.23c |
| v8 (exposure 0.843) FP64, F from np 4/5 | weak | 1.19c | 1.23c | 1.23c | 1.23c | 1.23c | 1.24c | 1.24c |
| v7 mixed, F from np 1 | strong | 1.38c | 1.33c | 1.00c | 1.03c | 1.03b | 1.31b | 1.71l |
| v8 mixed, F from np 1 | strong | 1.74c | 1.64c | 1.20c | 1.19c | 1.13b | 1.38b | 1.75l |
| v7 mixed, F from np 1 | weak | 1.30c | 1.32c | 1.32c | 1.33c | 1.33c | 1.33c | 1.33c |
| v8 mixed, F from np 1 | weak | 1.59c | 1.62c | 1.62c | 1.62c | 1.63c | 1.63c | 1.63c |
| v7 FP64, F from np 1 | strong | 1.30c | 1.28c | 0.98c | 1.01c | 1.02b | 1.30b | 1.70l |
| v8 FP64, F from np 1 | strong | 1.61c | 1.55c | 1.16c | 1.16c | 1.11b | 1.36b | 1.74l |
| v7 FP64, F from np 1 | weak | 1.25c | 1.27c | 1.27c | 1.27c | 1.27c | 1.28c | 1.28c |
| v8 FP64, F from np 1 | weak | 1.50c | 1.53c | 1.54c | 1.54c | 1.54c | 1.54c | 1.54c |
| v8 direct mixed (multigrid runs as calibration) | strong | 1.41c | 1.37c | 0.95c | 0.98c | 0.96b | 1.20b | 1.52l |
| v8 direct mixed (multigrid runs as calibration) | weak | 1.35c | 1.35c | 1.36c | 1.36c | 1.36c | 1.36c | 1.36c |
| v8 direct FP64 (multigrid runs as calibration) | strong | 1.10c | 1.08c | 0.85c | 0.89c | 0.92b | 1.17b | 1.51l |
| v8 direct FP64 (multigrid runs as calibration) | weak | 1.08c | 1.08c | 1.08c | 1.08c | 1.08c | 1.08c | 1.09c |

(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED, network ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)
phi v7 0.275 -> v8 0.369; latency exposure ours v7 1.596 -> v8 0.843
c_cell [ns per cell per step] v7 -> v8: stock 274.6 -> 211.7, x4 329.2 -> 257.2, x16 373.8 -> 298.3
c_cell multigrid runs (direct) mixed / FP64: stock 297.6 / 327.0, x4 338.5 / 393.4, x16 334.3 / 439.5
