Break-even box mesh (HYPOTHETICAL: per-cell costs and bytes from the 60x76x90 calibration; dt interpolated as nx^-1.09 between the two measured CFL dts)
| box mesh | cells/box (x pimpleFoam's 60k) | dt | min speedup as built | O-016+ & O-015 | all three |
|---|---|---|---|---|---|
| 40x50x60 | 120k (2.00x) | 0.271 | 0.89 | 1.75 | 1.79 |
| 44x56x66 | 163k (2.71x) | 0.244 | 0.71 | 1.37 | 1.40 |
| 48x60x72 | 207k (3.46x) | 0.222 | 0.57 | 1.10 | 1.12 |
| 50x63x75 | 236k (3.94x) | 0.212 | 0.51 | 0.98 | 1.01 |
| 52x66x78 | 268k (4.46x) | 0.203 | 0.46 | 0.88 | 0.90 |
| 54x68x81 | 297k (4.96x) | 0.195 | 0.42 | 0.80 | 0.82 |
| 56x71x84 | 334k (5.57x) | 0.188 | 0.38 | 0.72 | 0.74 |
| 60x76x90 | 410k (6.84x) | 0.174 | 0.31 | 0.60 | 0.61 |
