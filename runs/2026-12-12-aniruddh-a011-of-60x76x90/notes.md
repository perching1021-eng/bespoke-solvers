## Question
A-011 (Aniruddh, 2026-12-12): does pimpleFoam itself pass ADR-0007 gate B.3b? This run is pimpleFoam with the stock numerics on the
refined mesh **60x76x90 per box**, for comparison with the stock 40x50x30 (record `o007-of-consistent`) and the other A-011 meshes.

## Setup
- `MESH=60x76x90 DT=0.125 run_accuracy.sh 8 a011-of-60x76x90` from worktree `wt-ofref` at a66d907 (merged as #50), on `aniruddh-lab-12900k` (slot P/E of
  the lab queue, untimed). blockMesh with the stock grading and the cell counts above; the turbulent stock field is mapped onto it with
  `mapFields -consistent` from a stock-mesh copy at $t = 0$.
- Constant-Courant $\Delta t = 0.125$ (stock: 0.2 at $n_x = 40$). Courant mean of means 0.301, max 0.972 over 36002 steps.
- $t = 0$–4500. The interval [0, 1500] is discarded; halves (1500, 3000] and (3000, 4500]; `to_profile.py --start 1500 --times 3000 4500`
  (force-based $u_\tau$), `compare.py --halves` against MKM.

## Transient (orch's #50 review note)
$\mathrm{Re}_\tau$ from the logged forcing gradient in 300-unit windows (`forcing_retau.txt`). Averaging starts at $t = 1500$:
```
t     0.0-  300.0 (  2400 steps): Re_tau  378.6
t   300.0-  600.0 (  2400 steps): Re_tau  386.9
t   600.0-  900.0 (  2400 steps): Re_tau  383.5
t   900.0- 1200.0 (  2400 steps): Re_tau  385.8
t  1200.0- 1500.0 (  2400 steps): Re_tau  385.1
...
t  1500.0- 1800.0 (  2400 steps): Re_tau  386.6
t  1800.0- 2100.0 (  2400 steps): Re_tau  386.2
t  2100.0- 2400.0 (  2400 steps): Re_tau  386.6
t  2400.0- 2700.0 (  2400 steps): Re_tau  385.1
t  2700.0- 3000.0 (  2400 steps): Re_tau  383.3
t  3000.0- 3300.0 (  2400 steps): Re_tau  386.0
t  3300.0- 3600.0 (  2400 steps): Re_tau  381.6
t  3600.0- 3900.0 (  2400 steps): Re_tau  384.8
t  3900.0- 4200.0 (  2400 steps): Re_tau  384.7
t  4200.0- 4500.0 (  2400 steps): Re_tau  383.3
mean over (1500, 4500]: 24000 steps, Re_tau 384.8  (spread of 10 window means: sd 1.7, sd/sqrt(n) 0.5)
```

## Result
| quantity | $\varepsilon$ | $\sigma$ (halves) |
|---|---|---|
| U+ | 0.0142 | 0.0008 |
| urms+ | 0.0626 | 0.0082 |
| vrms+ | 0.0643 | 0.0108 |
| wrms+ | 0.0716 | 0.0076 |
| uv+ | 0.0178 | 0.0051 |

$\mathrm{Re}_\tau$ = 384.8 (error 2.6 % against 392.24), averaging window 23.1 eddy turnovers.
Stock 40x50x30 (`o007-of-consistent`): U+ 0.1050, urms+ 0.1788, vrms+ 0.1861, wrms+ 0.1347, uv+ 0.0723, Re_tau 345.1 (12.6 %).
The B.3b evaluation of the OpenFOAM pairs is in the A-011 task notes and the A-011 message to orch.

## B.3b on pimpleFoam's pair 40x50x60 → 60x76x90 (`results/a011/b3b.py`, $k = 2$, bar = scorecard v2's OpenFOAM errors + 0.01)
| q | ε 40x50x60 (`a011-of-40x50x60`) | ε 60x76x90 | change | tol (a) | (a) | ε + kσ | bar | (b) |
|---|---|---|---|---|---|---|---|---|
| $U^+$ | 0.0158 | 0.0142 | −0.0016 | 0.0030 | pass | 0.0159 | 0.1150 | pass |
| $u'^+$ | 0.0654 | 0.0626 | −0.0028 | 0.0187 | pass | 0.0789 | 0.1888 | pass |
| $v'^+$ | 0.1008 | 0.0643 | −0.0364 | 0.0271 | pass | 0.0859 | 0.1961 | pass |
| $w'^+$ | 0.0835 | 0.0716 | −0.0119 | 0.0280 | pass | 0.0867 | 0.1447 | pass |
| $-\overline{u'v'}^+$ | 0.0316 | 0.0178 | −0.0138 | 0.0147 | pass | 0.0279 | 0.0823 | pass |

$\mathrm{Re}_\tau$ 377.7 → 384.8 (error 4.4 % → 2.6 %).

**Conclusion:** pimpleFoam passes B.3b on this pair as well. Every quantity improves on refinement, and $\mathrm{Re}_\tau$ moves towards
the DNS. On its stock pair (40x50x30 → 60x76x45, `a011-of-60x76x45`) it passed too. So pimpleFoam meets the full refinement check,
parts (a) and (b), on both pairs tested. Our solver fails part (a) on 40x50x60 → 60x76x90 ($u'^+$ 0.065 → 0.091, `o009-ours-60x76x90-v1`).

A second run of this mesh on `aniruddh-lab-12900k-4` (same script, ETA ~18:10 UTC) will give the run-to-run spread.

Caveat: the Courant maximum 0.972 is the largest over all 36 002 steps, mapped start included; the mean of means is 0.301, as stock.

## Reproducibility (added 2026-12-12 18:00 UTC)
A duplicate of this run on `aniruddh-lab-12900k-4` (lab-4; queue job 150-P, same worktree build a66d907, np 8 with the same `simple`
decomposition, P-cores 0–7, finished 17:55 UTC) gives **bitwise-identical** `profile.csv`, `profile_h1.csv` and `profile_h2.csv`
(`cmp`), so the same $\varepsilon$ table and $\mathrm{Re}_\tau$ 384.82. pimpleFoam is deterministic for a fixed build and decomposition across
these two machines. It therefore says nothing about the chaotic run-to-run spread. For that, lab-4 job 151-P repeats the run with np 6
(decomposition (1 3 2) instead of (1 4 2): different round-off, a different trajectory); its record will be `a011-of-60x76x90-np6`.
