## Question
A-011 (Aniruddh, 2026-12-12): does pimpleFoam itself pass ADR-0007 gate B.3b? This run is pimpleFoam with the stock numerics on the
refined mesh **40x50x60 per box**, for comparison with the stock 40x50x30 (record `o007-of-consistent`) and the other A-011 meshes.

## Setup
- `MESH=40x50x60 DT=0.2 run_accuracy.sh 8 a011-of-40x50x60` from worktree `wt-ofref` at a66d907 (merged as #50), on `aniruddh-lab-12900k` (slot P/E of
  the lab queue, untimed). blockMesh with the stock grading and the cell counts above; the turbulent stock field is mapped onto it with
  `mapFields -consistent` from a stock-mesh copy at $t = 0$.
- Constant-Courant $\Delta t = 0.2$ (stock: 0.2 at $n_x = 40$). Courant mean of means 0.317, max 0.979 over 22502 steps.
- $t = 0$–4500. The interval [0, 1500] is discarded; halves (1500, 3000] and (3000, 4500]; `to_profile.py --start 1500 --times 3000 4500`
  (force-based $u_\tau$), `compare.py --halves` against MKM.

## Transient (orch's #50 review note)
$\mathrm{Re}_\tau$ from the logged forcing gradient in 300-unit windows (`forcing_retau.txt`). Averaging starts at $t = 1500$:
```
t    0.0-  300.0 ( 4498 samples): Re_tau  374.7
t  300.0-  600.0 ( 4500 samples): Re_tau  375.2
t  600.0-  900.0 ( 4500 samples): Re_tau  377.3
t  900.0- 1200.0 ( 4500 samples): Re_tau  375.1
t 1200.0- 1500.0 ( 4500 samples): Re_tau  376.1
t 1500.0- 1800.0 ( 4500 samples): Re_tau  378.4
t 1800.0- 2100.0 ( 4500 samples): Re_tau  378.4
t 2100.0- 2400.0 ( 4500 samples): Re_tau  376.0
t 2400.0- 2700.0 ( 4500 samples): Re_tau  376.9
t 2700.0- 3000.0 ( 4500 samples): Re_tau  378.2
t 3000.0- 3300.0 ( 4500 samples): Re_tau  377.1
t 3300.0- 3600.0 ( 4500 samples): Re_tau  378.2
t 3600.0- 3900.0 ( 4500 samples): Re_tau  376.2
t 3900.0- 4200.0 ( 4500 samples): Re_tau  376.3
t 4200.0- 4500.0 ( 4500 samples): Re_tau  382.0
```

## Result
| quantity | $\varepsilon$ | $\sigma$ (halves) |
|---|---|---|
| U+ | 0.0158 | 0.0013 |
| urms+ | 0.0654 | 0.0046 |
| vrms+ | 0.1008 | 0.0082 |
| wrms+ | 0.0835 | 0.0118 |
| uv+ | 0.0316 | 0.0053 |

$\mathrm{Re}_\tau$ = 377.7 (error 4.4 % against 392.24), averaging window 22.7 eddy turnovers.
Stock 40x50x30 (`o007-of-consistent`): U+ 0.1050, urms+ 0.1788, vrms+ 0.1861, wrms+ 0.1347, uv+ 0.0723, Re_tau 345.1 (12.6 %).
The B.3b evaluation of the OpenFOAM pairs is in the A-011 task notes and the A-011 message to orch.
