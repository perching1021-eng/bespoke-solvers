| config | grid | ms/step | solve ms/step (max over ranks) | F | timer overhead | smooth | residual | restrict | prolong | ghosts | coarse | other | MPI (comm) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| n1-mgt | 1x1x1 | 106.9 | 35.99 | 1.32 | +nan % | 41.1 % | 10.4 % | 11.7 % | 23.7 % | 6.2 % | 0.7 % | 6.2 % | 0.0 % |
| n5-mgt | 1x1x5 | 30.6 | 10.81 | 1.33 | +3.6 % | 30.8 % | 11.1 % | 11.5 % | 17.1 % | 19.1 % | 2.3 % | 8.1 % | 18.2 % |
| n5-mxt | 1x1x5 | 29.8 | 10.45 | 1.29 | +nan % | 23.1 % | 10.2 % | 9.1 % | 21.3 % | 15.7 % | 2.4 % | 18.3 % | 15.6 % |
| n4-mgt | 4x1x1 | 47.0 | 21.55 | 2.34 | +nan % | 31.4 % | 6.8 % | 21.6 % | 19.1 % | 13.7 % | 1.1 % | 6.3 % | 10.4 % |
| x4n4-mgt | 4x1x1 | 200.8 | 85.98 | nan | +nan % | 36.1 % | 10.6 % | 15.1 % | 13.1 % | 16.1 % | 0.3 % | 8.7 % | 5.9 % |

max over ranks / rank 0, per kernel (load imbalance and waiting):
  n5-mgt: smooth 1.00, residual 1.02, restrict 1.02, prolong 1.00, ghosts 1.00, coarse 1.03, other 1.16
  n4-mgt: smooth 1.00, residual 1.00, restrict 1.00, prolong 2.03, ghosts 1.06, coarse 1.00, other 1.00
  x4n4-mgt: smooth 1.00, residual 1.00, restrict 1.00, prolong 1.43, ghosts 1.01, coarse 1.00, other 1.02
