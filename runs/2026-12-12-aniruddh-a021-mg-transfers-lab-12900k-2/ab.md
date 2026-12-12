| np | grid | FFT solve ms/step | A solve | B solve | B/A | F A | F B | step FFT / A / B ms |
|---|---|---|---|---|---|---|---|---|
| 1 | 1x1x1 | 27.25 | 35.94 (35.72–35.97) | 27.00 (26.82–27.10) | 0.751 | 1.32 | 0.99 | 98.5 / 106.9 / 97.9 |
| 5 | 1x1x5 | 8.10 | 10.53 (10.48–11.37) | 8.80 (8.71–9.49) | 0.835 | 1.30 | 1.09 | 27.8 / 29.7 / 28.0 |

| B with timers | solve ms/step | smooth | residual | restrict | prolong | ghosts | coarse | other |
|---|---|---|---|---|---|---|---|---|
| n1-Bt (1x1x1) | 27.05 | 54.9 % | 13.7 % | 7.9 % | 6.0 % | 8.3 % | 0.9 % | 8.3 % |
| n5-Bt (1x1x5) | 8.87 | 36.3 % | 13.3 % | 10.3 % | 4.1 % | 23.4 % | 2.8 % | 10.0 % |
| n4-Bt (4x1x1) | 18.58 | 36.4 % | 8.0 % | 22.2 % | 8.9 % | 15.8 % | 1.3 % | 7.3 % |

n5-A-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2
n5-B-res: relative residual after 2 cycles (last solve) 5.7961270500e-03, cycles/solve 2
