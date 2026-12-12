## Question
A-011 (Aniruddh, 2026-12-12): does pimpleFoam itself pass ADR-0007 gate B.3b? This run is pimpleFoam with the stock numerics on the
refined mesh **60x76x45 per box**, for comparison with the stock 40x50x30 (record `o007-of-consistent`) and the other A-011 meshes.

## Setup
- `MESH=60x76x45 DT=0.125 run_accuracy.sh 8 a011-of-60x76x45` from worktree `wt-ofref` at a66d907 (merged as #50), on `aniruddh-lab-12900k-2` (slot P/E of
  the lab queue, untimed). blockMesh with the stock grading and the cell counts above; the turbulent stock field is mapped onto it with
  `mapFields -consistent` from a stock-mesh copy at $t = 0$.
- Constant-Courant $\Delta t = 0.125$ (stock: 0.2 at $n_x = 40$). Courant mean of means 0.281, max 0.816 over 36002 steps.
- $t = 0$–4500. The interval [0, 1500] is discarded; halves (1500, 3000] and (3000, 4500]; `to_profile.py --start 1500 --times 3000 4500`
  (force-based $u_\tau$), `compare.py --halves` against MKM.

## Transient (orch's #50 review note)
$\mathrm{Re}_\tau$ from the logged forcing gradient in 300-unit windows (`forcing_retau.txt`). Averaging starts at $t = 1500$:
```
t    0.0-  300.0 ( 7198 samples): Re_tau  370.5
t  300.0-  600.0 ( 7200 samples): Re_tau  363.4
t  600.0-  900.0 ( 7200 samples): Re_tau  363.1
t  900.0- 1200.0 ( 7200 samples): Re_tau  367.4
t 1200.0- 1500.0 ( 7200 samples): Re_tau  362.7
t 1500.0- 1800.0 ( 7200 samples): Re_tau  362.4
t 1800.0- 2100.0 ( 7200 samples): Re_tau  362.2
t 2100.0- 2400.0 ( 7200 samples): Re_tau  367.9
t 2400.0- 2700.0 ( 7200 samples): Re_tau  363.1
t 2700.0- 3000.0 ( 7200 samples): Re_tau  362.0
t 3000.0- 3300.0 ( 7200 samples): Re_tau  366.4
t 3300.0- 3600.0 ( 7200 samples): Re_tau  363.2
t 3600.0- 3900.0 ( 7200 samples): Re_tau  363.2
t 3900.0- 4200.0 ( 7200 samples): Re_tau  367.5
t 4200.0- 4500.0 ( 7200 samples): Re_tau  363.8
```

## Result
| quantity | $\varepsilon$ | $\sigma$ (halves) |
|---|---|---|
| U+ | 0.0462 | 0.0014 |
| urms+ | 0.0835 | 0.0168 |
| vrms+ | 0.1203 | 0.0067 |
| wrms+ | 0.1089 | 0.0090 |
| uv+ | 0.0377 | 0.0074 |

$\mathrm{Re}_\tau$ = 364.1 (error 7.8 % against 392.24), averaging window 21.8 eddy turnovers.
Stock 40x50x30 (`o007-of-consistent`): U+ 0.1050, urms+ 0.1788, vrms+ 0.1861, wrms+ 0.1347, uv+ 0.0723, Re_tau 345.1 (12.6 %).
The B.3b evaluation of the OpenFOAM pairs is in the A-011 task notes and the A-011 message to orch.

## B.3b applied to pimpleFoam (`results/a011/b3b.py`, k and slack from spec.json)
Pair: stock 40x50x30 (`o007-of-consistent`, base) vs this 60x76x45 run (refined 1.5x in every direction).
```
  q       eps_base  eps_ref    diff  tol(a) (a)     eps+ks     bar (b)
  U+        0.1050   0.0462 -0.0588  0.0043 PASS    0.0491  0.1150 PASS
  urms+     0.1788   0.0835 -0.0953  0.0385 PASS    0.1170  0.1888 PASS
  vrms+     0.1861   0.1203 -0.0658  0.0375 PASS    0.1336  0.1961 PASS
  wrms+     0.1347   0.1089 -0.0258  0.0368 PASS    0.1268  0.1447 PASS
  uv+       0.0723   0.0377 -0.0346  0.0266 PASS    0.0524  0.0823 PASS
  Re_tau base 345.1 ref 364.1; rel err 12.6 % -> 7.8 %

```
Part (a), not significantly worse: PASS on every quantity (all improve). Part (b), the refined run passes the OpenFOAM bar: PASS. So pimpleFoam passes B.3b on its own stock mesh.
