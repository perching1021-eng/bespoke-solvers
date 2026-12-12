## Network: spec (ASSUMED: 12.5 GB/s per node, 2 us p2p, 3 us collective, 48 ranks/node)

| option | strong 1e3 / 1e4 / 1e5: x vs pimpleFoam | weak 1e3 / 1e4 / 1e5 | gain vs as built at 1e4 (strong / weak) | bound at 1e4 / 1e5 (strong) |
|---|---|---|---|---|
| as built (scorecard v2) | 0.77 / 0.44 / 0.31 | 0.70 / 0.59 / 0.45 | +0 % / +0 % | bandwidth / bandwidth |
| O-016 strict: 12 -> 4 all-to-alls | 0.96 / 0.60 / 0.44 | 0.94 / 0.78 / 0.59 | +34 % / +33 % | bandwidth / bandwidth |
| O-016+: also halo 12 -> 4 faces, 2/3 Poisson compute (ASSUMED) | 1.22 / 0.77 / 0.57 | 1.18 / 1.00 / 0.78 | +73 % / +71 % | bandwidth / bandwidth |
| O-015: FP32 transposes (half the bytes) | 0.89 / 0.54 / 0.34 | 0.86 / 0.71 / 0.53 | +21 % / +22 % | bandwidth / bandwidth |
| A-004*: no y-transposes (UPPER BOUND) | 0.83 / 0.53 / 0.34 | 0.82 / 0.70 / 0.52 | +20 % / +20 % | bandwidth / bandwidth |
| O-016 + O-015 | 1.05 / 0.65 / 0.46 | 1.02 / 0.85 / 0.63 | +46 % / +45 % | bandwidth / bandwidth |
| O-016+ + O-015 | 1.34 / 0.85 / 0.60 | 1.32 / 1.12 / 0.85 | +92 % / +90 % | compute / bandwidth |
| O-016 + A-004* | 1.02 / 0.64 / 0.46 | 1.01 / 0.84 / 0.63 | +45 % / +44 % | bandwidth / bandwidth |
| O-015 + A-004* | 0.97 / 0.60 / 0.35 | 0.95 / 0.79 / 0.57 | +35 % / +35 % | bandwidth / bandwidth |
| O-016+ + O-015 + A-004* (all three) | 1.40 / 0.90 / 0.61 | 1.39 / 1.18 / 0.88 | +102 % / +101 % | compute / bandwidth |

## Network: sensitivity: node bandwidth x2 (25 GB/s)

| option | strong 1e3 / 1e4 / 1e5: x vs pimpleFoam | weak 1e3 / 1e4 / 1e5 | gain vs as built at 1e4 (strong / weak) | bound at 1e4 / 1e5 (strong) |
|---|---|---|---|---|
| as built (scorecard v2) | 0.97 / 0.59 / 0.40 | 0.90 / 0.79 / 0.63 | +0 % / +0 % | compute / bandwidth |
| O-016 strict: 12 -> 4 all-to-alls | 1.11 / 0.74 / 0.58 | 1.10 / 0.97 / 0.79 | +25 % / +23 % | compute / bandwidth |
| O-016+: also halo 12 -> 4 faces, 2/3 Poisson compute (ASSUMED) | 1.41 / 0.95 / 0.74 | 1.39 / 1.25 / 1.03 | +59 % / +57 % | compute / bandwidth |
| O-015: FP32 transposes (half the bytes) | 1.06 / 0.68 / 0.43 | 1.04 / 0.91 / 0.71 | +15 % / +15 % | compute / bandwidth |
| A-004*: no y-transposes (UPPER BOUND) | 1.01 / 0.68 / 0.43 | 1.01 / 0.90 / 0.70 | +14 % / +13 % | compute / bandwidth |
| O-016 + O-015 | 1.17 / 0.79 / 0.60 | 1.16 / 1.03 / 0.83 | +32 % / +30 % | compute / bandwidth |
| O-016+ + O-015 | 1.50 / 1.02 / 0.76 | 1.48 / 1.33 / 1.09 | +71 % / +68 % | compute / bandwidth |
| O-016 + A-004* | 1.15 / 0.78 / 0.60 | 1.15 / 1.02 / 0.83 | +32 % / +29 % | compute / bandwidth |
| O-015 + A-004* | 1.11 / 0.73 / 0.45 | 1.11 / 0.97 / 0.75 | +23 % / +23 % | compute / bandwidth |
| O-016+ + O-015 + A-004* (all three) | 1.53 / 1.05 / 0.78 | 1.53 / 1.38 / 1.12 | +77 % / +74 % | compute / bandwidth |
