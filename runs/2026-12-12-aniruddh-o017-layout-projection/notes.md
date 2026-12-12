## Question
O-017 (Aniruddh via orch, 2026-12-12): which decomposition and pressure solve **projects** at least as well as pimpleFoam
asymptotically? Asymptotically means a cost ratio (pimpleFoam ÷ ours, per unit simulated time) $\ge 1$ at the large-$p$ end that is
not still falling. Strong and weak, $10^3$–$10^6$ ranks.

## Setup
- `python3 results/o017proj/layouts.py`.
- **Model:** `bench/model/geometry.py` at 13e0a69 (branch `aniruddh/O-017-model-layouts`, protected PR) with the O-017 options. It
  reproduces the scorecard v2 card and the doubled-bandwidth card byte for byte, and its self-tests pass.
- **Calibration:** scorecard v2's (manifest `results/eval/scorecard-v2/manifest.json`, via `results/o016proj/project_options.py`).
  Strong: $10^9$ pimpleFoam cells. Weak: 4 boxes per rank.
- **Meshes:** 60x76x90 ($\Delta t$ from v2) and 40x50x60 ($\Delta t = 0.2709$).
- **Cuts:** none, or O-016+ & O-015 (as in `o016-projection-a2a-options`; the O-016+ halo and compute parts are ASSUMED).
- **Networks:**
  - the spec's (2 µs p2p, 3 µs collective, 12.5 GB/s per node, 48 ranks per node; ASSUMED);
  - the same with a bisection-limited all-to-all ($m_0$ = 128 nodes, exponent 1/3; ASSUMED).
  - Both add on-node all-to-all at 100 GB/s per node and 0.5 µs (ASSUMED).

### Layouts
- **x-pencil as built.**
- **x-pencil with the $y$ communicator node-local.**
- **y-pencil $p_x \times 1 \times p_z$:** 6 all-to-alls per solve, 4 in `x` and 2 in `z` (`kb/techniques/y-pencil-home-layout.md`).
  With and without a node-local `x` comm.
- **Halo-only multigrid on the y-pencil grid** (no all-to-all), all ASSUMED:
  - cost factor $F$ = 4, 10 or 14 times the direct solve's compute share (measured $\phi_3 = 0.281$ of a step with 3 solves);
  - 4 V-cycles per solve (warm start), plus a variant with +1 V-cycle per decade of $p$;
  - 6 plane exchanges per level;
  - 2 reductions per cycle.

## Result (PROJECTED; every network and multigrid parameter ASSUMED)
Full tables: `layouts.md`; machine-readable: `layouts.json`. Cost ratio at $10^3$ / $10^5$ / $10^6$ ranks, weak (strong):

| mesh, cuts | network | x-pencil as built | y-pencil, x node-local | multigrid F=4 | multigrid F=10 |
|---|---|---|---|---|---|
| 60x76x90, none | injection | 0.70 / 0.45 / 0.28 | 0.90 / 0.83 / 0.58 | 0.70 flat | 0.39 flat |
| 60x76x90, O-016+ & O-015 | injection | 1.32 / 0.85 / 0.53 | **1.63 / 1.51 / 1.38** (strong 1.56 / 1.66 / 1.43) | **1.28 flat** | 0.87 flat |
| 60x76x90, O-016+ & O-015 | bisection | 1.32 / 0.79 / 0.47 | **1.63 / 1.34 / 1.15** (strong 1.56 / 1.57 / 1.39) | 1.28 flat | 0.87 flat |
| 40x50x60, none | injection | 1.63 / 0.94 / 0.53 | 2.14 / 1.92 / 1.34 | 1.65 flat | 0.92 flat |
| 40x50x60, O-016+ & O-015 | injection | 3.03 / 1.75 / 1.00 | 3.85 / 3.52 / 3.22 | 3.02 flat | 2.07 flat |
| 40x50x60, O-016+ & O-015 | bisection | 3.03 / 1.65 / 0.91 | 3.85 / 3.13 / 2.68 | 3.02 flat | 2.07 flat |

**Reading:**
- **y-pencils.** With O-016+ & O-015, y-pencils stay $\ge 1$ at $10^6$ ranks on both meshes and both networks: 1.15–1.43 on 60x76x90.
  They still decay slowly: the weak ratio changes by ×0.92 (injection) and ×0.86 (bisection) over the last decade.
- **Multigrid.** It is flat, as the asymptotic analysis says. On 60x76x90 it is $\ge 1$ only if its cost factor is below about 6 (F=4:
  1.28; F=10: 0.87). Its strong ratios grow at the largest $p$, because the model gives pimpleFoam its measured 394 collectives per step.
- **As built.** The x-pencils fall below 1 at $10^5$–$10^6$ in every scenario, and they have no valid grid at $10^6$ strong.
- **Node-locality.** Node-local placement helps at $10^3$–$10^5$. At $10^6$ the best grids prefer balanced communicators, so the two
  y-pencil rows meet.

## Caveats
- **y-pencil transposes.** The y-pencil compute uses the as-built $c_\text{cell}$. The 2 extra on-node transposes per solve add
  pack/unpack work that is not charged here: an optimism of a few percent.
- **Calibration.** 40x50x60 uses the 60x76x90 calibration, as in `o016-projection-asymptote`.
- **Multigrid cost factor.** The ASSUMED range comes from CaNS-EIGEN (claimed) and has not been measured on our grid.
