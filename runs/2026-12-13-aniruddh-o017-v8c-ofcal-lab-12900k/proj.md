| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| v8c as published (pimpleFoam stock/x4/x16) | strong | 1.41c | 1.37c | 1.06c | 1.20c | 1.14b | 1.43b | 1.84l |
| v8c as published (pimpleFoam stock/x4/x16) | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| v8c, pimpleFoam + b23 (90k/rank) + s6 (10k/rank) | strong | 1.41c | 1.37c | 1.17c | 1.20c | 1.31b | 1.64b | 2.12l |
| v8c, pimpleFoam + b23 (90k/rank) + s6 (10k/rank) | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| pimpleFoam point used (5 points) | strong | x16 | x16 | b23 | x4 | s6 | s6 | s6 |
| pimpleFoam point used (5 points) | weak | x16 | x16 | x16 | x16 | x16 | x16 | x16 |

(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED, network ASSUMED; ours as v8c)
pimpleFoam c_cell [ns per cell per step, compute only]: stock (15,000/rank, np 4) 1744.2, x4 (60,000/rank, np 4) 2634.7, x16 (240,000/rank, np 4) 3905.6, b23 (90,000/rank, np 4) 3014.0, s6 (10,000/rank, np 6) 2192.2
per-round c_cell [ns]: b23 3008.9 / 3012.0 / 3017.8; s6 2296.5 / 2188.5 / 2249.3; x4c 2614.5 / 2631.6 / 2623.3
x4 control: o014comm 2634.7 ns, job 331 x4c 2624.6 ns
