| np | grid (mg) | FFT solve ms/step | A solve | B solve | B/A | F A | F B | step FFT / A / B ms |
|---|---|---|---|---|---|---|---|---|
| 1 | 1x1x1 | 27.20 | 27.02 (27.00–27.17) | 26.89 (26.86–26.96) | 0.995 | 0.99 | 0.99 | 98.6 / 98.0 / 97.8 |
| 4 | 4x1x1 | 9.18 | 18.59 (18.42–20.02) | 18.22 (18.14–19.57) | 0.980 | 2.03 | 1.99 | 31.8 / 44.1 / 43.8 |
| 5 | 1x1x5 | 8.09 | 8.80 (8.72–9.92) | 8.37 (8.22–9.48) | 0.951 | 1.09 | 1.03 | 27.7 / 28.0 / 27.5 |
| 8 | 4x1x2 | 7.71 | 25.24 (25.11–26.06) | 24.71 (24.60–25.02) | 0.979 | 3.27 | 3.20 | 22.9 / 43.6 / 43.3 |

| B with timers | solve ms/step | smooth | residual | restrict | prolong | ghosts | coarse | other | MPI (comm) |
|---|---|---|---|---|---|---|---|---|---|
| n5-Bt (1x1x5) | 8.40 | 39.7 % | 13.6 % | 11.4 % | 4.3 % | 17.5 % | 2.9 % | 10.6 % | 16.7 % |
| n4-Bt (4x1x1) | 18.33 | 38.0 % | 8.0 % | 22.7 % | 9.0 % | 13.4 % | 1.3 % | 7.5 % | 10.4 % |
| n8-Bt (4x1x2) | 24.20 | 24.2 % | 6.6 % | 38.2 % | 15.8 % | 9.5 % | 1.2 % | 4.5 % | 15.1 % |

Ghost exchange per level, B with timers (first repeat; rank 0; us per call = time / calls; share = of the ghosts kernel):
  n5-Bt (1x1x5):
    L0 5400 cells/5 ranks: 11700 calls, 14.7 us/call, MPI 82 %, 39 % of ghosts (max/r0 1.00)
    L1 2700 cells/5 ranks: 12600 calls, 10.2 us/call, MPI 94 %, 29 % of ghosts (max/r0 1.06)
    L2 450 cells/5 ranks: 12600 calls, 6.2 us/call, MPI 97 %, 18 % of ghosts (max/r0 1.05)
    L3 75 cells/5 ranks: 12600 calls, 4.4 us/call, MPI 98 %, 13 % of ghosts (max/r0 1.01)
    L4 25 cells/5 ranks: 1800 calls, 4.3 us/call, MPI 98 %, 2 % of ghosts (max/r0 1.00)
  n4-Bt (4x1x1):
    L0 5400 cells/4 ranks: 11700 calls, 35.1 us/call, MPI 35 %, 56 % of ghosts (max/r0 1.13)
    L1 2700 cells/4 ranks: 12600 calls, 15.8 us/call, MPI 49 %, 27 % of ghosts (max/r0 1.04)
    L3 450 cells/2 ranks: 12600 calls, 9.0 us/call, MPI 61 %, 16 % of ghosts (max/r0 1.00)
    L5 75 cells/1 ranks: 12600 calls, 0.4 us/call, MPI 0 %, 1 % of ghosts (max/r0 1.00)
    L6 25 cells/1 ranks: 1800 calls, 0.2 us/call, MPI 0 %, 0 % of ghosts (max/r0 1.00)
  n8-Bt (4x1x2):
    L0 5400 cells/8 ranks: 11700 calls, 29.1 us/call, MPI 69 %, 50 % of ghosts (max/r0 1.15)
    L2 2700 cells/4 ranks: 12600 calls, 17.9 us/call, MPI 50 %, 33 % of ghosts (max/r0 1.06)
    L4 450 cells/2 ranks: 12600 calls, 8.5 us/call, MPI 54 %, 16 % of ghosts (max/r0 1.18)
    L6 75 cells/1 ranks: 12600 calls, 0.5 us/call, MPI 0 %, 1 % of ghosts (max/r0 1.00)
    L7 25 cells/1 ranks: 1800 calls, 0.3 us/call, MPI 0 %, 0 % of ghosts (max/r0 1.00)
n5-A-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2
n5-B-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2
n4-A-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2
n4-B-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2
