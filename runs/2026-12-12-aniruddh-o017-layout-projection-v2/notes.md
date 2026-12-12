## Question
O-017: the layout projection again, after orch's #52 review. **It supersedes `o017-layout-projection`**, whose y-pencil rows used grids
that the transpose plan cannot realise.

## What changed
`bench/model/geometry.py` (#52, second commit): with all-to-alls, y-pencils need $p_x \le \min(N_y, N_z)$ and $p_z \le N_x$, as the
transpose plan in `kb/techniques/y-pencil-home-layout.md` requires. The multigrid rows (no all-to-all) keep only the home-grid limits.
- Scorecard v2 and sens-bw2x still reproduce byte for byte, and the self-tests pass (case 6 rewritten as orch asked).
- Script, calibration, meshes, cuts, networks and every ASSUMED parameter are otherwise as in `o017-layout-projection`.

## Result (PROJECTED; network and multigrid parameters ASSUMED)
Full tables: `layouts.md` / `layouts.json`. Weak (strong) cost ratio, pimpleFoam ÷ ours, at $10^3$ / $10^5$ / $10^6$ ranks:

| mesh, cuts | network | x-pencil as built | y-pencil, x node-local | multigrid F=4 | multigrid F=10 |
|---|---|---|---|---|---|
| 60x76x90, O-016+ & O-015 | injection | 1.32 / 0.85 / 0.53 (1.34 / 0.60 / n/a) | 1.63 / 1.51 / 1.09 (1.56 / 1.32 / n/a) | 1.28 / 1.29 / 1.29 | 0.87 / 0.88 / 0.88 |
| 60x76x90, O-016+ & O-015 | bisection | 1.32 / 0.79 / 0.47 | 1.63 / 1.34 / 0.86 (1.56 / 1.24 / n/a) | 1.28 / 1.29 / 1.29 | 0.87 / 0.88 / 0.88 |
| 60x76x90, none | injection | 0.70 / 0.45 / 0.28 | 0.90 / 0.83 / 0.56 | 0.70 flat | 0.39 flat |
| 40x50x60, O-016+ & O-015 | injection | 3.03 / 1.75 / 1.00 | 3.85 / 3.52 / 2.39 (8.22 / 3.42 / n/a) | 3.02 flat | 2.07 flat |
| 40x50x60, O-016+ & O-015 | bisection | 3.03 / 1.65 / 0.91 | 3.85 / 3.13 / 1.92 | 3.02 flat | 2.07 flat |

**Reading:**
- **y-pencils decay** like every transpose layout, only later: ×0.72 (injection) and ×0.64 (bisection) over the last decade, weak,
  on 60x76x90. With strong scaling at $10^9$ cells they have no valid grid at $10^6$ ranks, the same cap as x-pencils.
- **Only multigrid is flat**, in both networks.
- **Break-even cost factor**, from the linear fit of $1/\text{ratio}$ in $F$ (weak, injection):
  - with O-016+, multigrid is $\ge 1$ on 60x76x90 only if $F \lesssim 6.7$, and on 40x50x60 if $F \lesssim 30$;
  - without O-016 it needs $F \lesssim 1.9$ on 60x76x90.
- **Strong multigrid ratios.** They grow at $\ge 3 \cdot 10^5$ because pimpleFoam's measured 394 collectives per step become its
  latency floor (ASSUMED $\alpha$).
