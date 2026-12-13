| size | variant | n | step ms (median) | step-io ms (median) | momentum ms (median) | poisson ms (median) | halo ms (median) | sgs ms (median) | step range, spread |
|---|---|---|---|---|---|---|---|---|---|
| x16 | b | 6 | 112.705 | 112.300 | 39.872 | 60.406 | 2.834 | 4.147 | 112.480–113.298, 0.7 % |
| x16 | bF | 6 | 102.528 | 102.120 | 28.745 | 61.287 | 2.848 | 4.150 | 102.292–102.780, 0.5 % |
| x16 | t | 6 | 102.493 | 102.078 | 29.350 | 60.588 | 2.853 | 4.140 | 101.989–102.773, 0.8 % |
| x16 | tF | 6 | 97.035 | 96.625 | 23.204 | 61.342 | 2.849 | 4.144 | 96.907–97.354, 0.5 % |
| c1 | b | 6 | 3.651 | 3.630 | 0.562 | 2.606 | 0.183 | 0.185 | 3.600–3.741, 3.9 % |
| c1 | bF | 6 | 3.678 | 3.655 | 0.604 | 2.590 | 0.183 | 0.184 | 3.611–3.757, 4.0 % |
| c1 | t | 6 | 3.630 | 3.627 | 0.569 | 2.592 | 0.182 | 0.184 | 3.534–3.654, 3.3 % |
| c1 | tF | 6 | 3.673 | 3.661 | 0.588 | 2.615 | 0.182 | 0.185 | 3.595–3.778, 5.0 % |

x16: bF/b step 0.9097 (-9.0 %), step-io 0.9094, momentum 0.7209 (-27.9 %), poisson 1.0146; step ranges separate
x16: tF/t step 0.9468 (-5.3 %), step-io 0.9466, momentum 0.7906 (-20.9 %), poisson 1.0124; step ranges separate
x16: t/b step 0.9094 (-9.1 %), step-io 0.9090, momentum 0.7361 (-26.4 %), poisson 1.0030; step ranges separate
x16: tF/b step 0.8610 (-13.9 %), step-io 0.8604, momentum 0.5820 (-41.8 %), poisson 1.0155; step ranges separate
c1: bF/b step 1.0075 (+0.8 %), step-io 1.0067, momentum 1.0757 (+7.6 %), poisson 0.9938; step ranges OVERLAP
c1: tF/t step 1.0118 (+1.2 %), step-io 1.0094, momentum 1.0338 (+3.4 %), poisson 1.0085; step ranges OVERLAP
c1: t/b step 0.9944 (-0.6 %), step-io 0.9992, momentum 1.0119 (+1.2 %), poisson 0.9948; step ranges OVERLAP
c1: tF/b step 1.0062 (+0.6 %), step-io 1.0085, momentum 1.0462 (+4.6 %), poisson 1.0033; step ranges OVERLAP
