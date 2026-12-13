| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| cells per rank (ours) | strong | 6,840,000 | 2,280,000 | 684,000 | 228,000 | 68,400 | 22,800 | 6,840 |
| cells per rank (ours) | weak | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 |
| v6 (F 1.09 everywhere) | strong | 1.24c | 1.22c | 0.96c | 0.99c | 1.01b | 1.29b | 1.70l |
| v6 (F 1.09 everywhere) | weak | 1.19c | 1.21c | 1.21c | 1.22c | 1.22c | 1.22c | 1.22c |
| v7 FP64, F from np 4/5 | strong | 1.07c | 1.06c | 0.86c | 0.91c | 1.01b | 1.29b | 1.70l |
| &nbsp;&nbsp;F(n) used | strong | 1.74 | 1.74 | 1.67 | 1.67 | 1.05 | 1.05 | 1.05 |
| v7 FP64, F from np 4/5 | weak | 1.03c | 1.06c | 1.06c | 1.06c | 1.06c | 1.07c | 1.07c |
| &nbsp;&nbsp;F(n) used | weak | 1.74 | 1.74 | 1.74 | 1.74 | 1.74 | 1.74 | 1.74 |
| v7 mixed, F from np 4/5 | strong | 1.25c | 1.22c | 0.94c | 0.98c | 1.03b | 1.30b | 1.70l |
| &nbsp;&nbsp;F(n) used | strong | 1.06 | 1.06 | 1.17 | 1.17 | 0.92 | 0.92 | 0.92 |
| v7 mixed, F from np 4/5 | weak | 1.20c | 1.22c | 1.22c | 1.22c | 1.23c | 1.23c | 1.23c |
| &nbsp;&nbsp;F(n) used | weak | 1.06 | 1.06 | 1.06 | 1.06 | 1.06 | 1.06 | 1.06 |
| v7 FP64, F from np 1 | strong | 1.30c | 1.28c | 0.98c | 1.01c | 1.02b | 1.30b | 1.70l |
| &nbsp;&nbsp;F(n) used | strong | 0.90 | 0.89 | 0.99 | 0.99 | 0.99 | 0.99 | 0.99 |
| v7 FP64, F from np 1 | weak | 1.25c | 1.27c | 1.27c | 1.27c | 1.27c | 1.28c | 1.28c |
| &nbsp;&nbsp;F(n) used | weak | 0.89 | 0.89 | 0.89 | 0.89 | 0.89 | 0.89 | 0.89 |
| v7 mixed, F from np 1 | strong | 1.38c | 1.33c | 1.00c | 1.03c | 1.03b | 1.31b | 1.71l |
| &nbsp;&nbsp;F(n) used | strong | 0.68 | 0.72 | 0.86 | 0.86 | 0.86 | 0.86 | 0.86 |
| v7 mixed, F from np 1 | weak | 1.30c | 1.32c | 1.32c | 1.33c | 1.33c | 1.33c | 1.33c |
| &nbsp;&nbsp;F(n) used | weak | 0.72 | 0.72 | 0.72 | 0.72 | 0.72 | 0.72 | 0.72 |

(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED; suffix: dominant term of ours, c compute, l latency, b bandwidth)
