| code | size | steps long/short | per step (start-up cancelled): Isend | Allreduce | Alltoall(v) | p2p kB sent | coll. total | MPI time share | median ms/step |
|---|---|---|---|---|---|---|---|---|---|
| of | stock | 105/25 | 1822 | 385.6 | 0.0 | 4604 | 386.6 | 9 % | 45.56 |
| of | x4 | 45/15 | 2112 | 405.4 | 0.0 | 11506 | 406.4 | 4 % | 248.72 |
| of | x16 | 25/10 | 2379 | 413.2 | 0.0 | 31728 | 414.2 | 3 % | 1248.42 |
| ours | stock | 205/55 | 50 | 4.0 | 12.0 | 853 | 4.0 | 9 % | 10.19 |
| ours | x4 | 125/35 | 50 | 4.0 | 12.0 | 2121 | 4.0 | 9 % | 52.79 |
| ours | x16 | 60/20 | 50 | 4.0 | 12.0 | 5922 | 4.0 | 9 % | 241.02 |

Latency exposure at 20 us injected per message/collective stage (x16, np 4):
| code | ms/step base | ms/step injected | injected delay per step per rank (ms) | exposure = extra / injected |
|---|---|---|---|---|
| of | 45.56 | 98.18 | 52.17 | 1.01 |
| of | 1248.42 | 1312.11 | 67.80 | 0.94 |
| ours | 10.19 | 11.66 | 1.41 | 1.04 |
| ours | 241.02 | 244.37 | 1.43 | 2.34 |
