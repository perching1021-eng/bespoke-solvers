| row | kind | 1e+03 | 3e+03 | 1e+04 | 3e+04 | 1e+05 | 3e+05 | 1e+06 |
|---|---|---|---|---|---|---|---|---|
| cells per rank (ours) | strong | 6,840,000 | 2,280,000 | 684,000 | 228,000 | 68,400 | 22,800 | 6,840 |
| v8c calibration point used | strong | x16 | x16 | b96 | b48 | b32 | b16 | b8 |
| cells per rank (ours) | weak | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 | 1,641,600 |
| v8c calibration point used | weak | x16 | x16 | x16 | x16 | x16 | x16 | x16 |
| v8c direct mixed, sized blocks (A-027) | strong | 1.41c | 1.37c | 1.06c | 1.20c | 1.14b | 1.43b | 1.84l |
| v8c direct mixed, sized blocks (A-027) | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |
| v8b direct mixed (4x1x1 stock/x4; reproduces v8b) | strong | 1.41c | 1.37c | 0.96c | 1.00c | 1.01b | 1.33b | 1.80l |
| v8b direct mixed (4x1x1 stock/x4; reproduces v8b) | weak | 1.36c | 1.36c | 1.36c | 1.36c | 1.37c | 1.37c | 1.37c |

(ratio = pimpleFoam / ours cost per unit simulated time, PROJECTED, network ASSUMED; suffix: dominant term of ours, c compute, l latency, b bandwidth)
c_cell [ns per cell per step, compute only] sized: b8 (4,864/rank) 237.1, b12 (10,944/rank) 223.6, b16 (19,456/rank) 210.5, b32 (77,824/rank) 213.3, b36 (98,496/rank) 225.6, b48 (175,104/rank) 243.8, b64 (311,296/rank) 260.7, b96 (700,416/rank) 294.8, x22 (410,400/rank) 292.1, x16 (1,641,600/rank) 334.3
c_cell v8b (4x1x1 stock/x4): stock (102,600/rank) 297.6, x4 (410,400/rank) 338.5, x16 (1,641,600/rank) 334.3
ours latency exposure 1.137 (v8b); pimpleFoam unchanged
