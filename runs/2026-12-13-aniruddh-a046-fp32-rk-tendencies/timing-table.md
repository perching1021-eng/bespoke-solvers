| size | variant | n | step ms (median) | step-io ms (median) | momentum ms (median) | poisson ms (median) | halo ms (median) | sgs ms (median) | step range, spread |
|---|---|---|---|---|---|---|---|---|---|
| x16 | b | 6 | 112.617 | 112.211 | 39.878 | 60.250 | 2.847 | 4.150 | 112.522–113.013, 0.4 % |
| x16 | f | 6 | 102.468 | 102.075 | 29.381 | 60.546 | 2.861 | 4.146 | 102.036–102.556, 0.5 % |
| c1 | b | 6 | 3.650 | 3.638 | 0.572 | 2.602 | 0.183 | 0.185 | 3.632–3.725, 2.5 % |
| c1 | f | 6 | 3.690 | 3.667 | 0.578 | 2.627 | 0.184 | 0.184 | 3.681–3.785, 2.8 % |

x16: f/b step 0.9099 (-9.0 %), step-io 0.9097, momentum 0.7368 (-26.3 %), poisson 1.0049; step ranges separate
c1: f/b step 1.0109 (+1.1 %), step-io 1.0079, momentum 1.0109 (+1.1 %), poisson 1.0095; step ranges OVERLAP
