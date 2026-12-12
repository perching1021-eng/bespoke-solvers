# O-017 layout study: a decomposition and pressure solve that projects asymptotically at least as well as pimpleFoam

_Draft, 2026-12-12 (aniruddh). Status: **PROJECTED only.** The network and every new model parameter are ASSUMED. Nothing here is a
measured speedup. Model options: PR #52 (protected, in review). Records: `o017-layout-projection-v2` (it supersedes
`o017-layout-projection`, whose y-pencil grids were infeasible: orch's #52 review)._

## 1. Question
Aniruddh (2026-12-12): the solver must at least **project** to be asymptotically better than pimpleFoam. Its cost ratio
(pimpleFoam ÷ ours, per unit simulated time) must be $\ge 1$ at the large-$p$ end and not still falling, in strong and weak scaling.
It need not win at every scale.

Today's x-pencil solver falls from 0.77 to 0.31 (strong) and from 0.70 to 0.28 (weak) between $10^3$ and $10^5$/$10^6$ ranks on the
scorecard mesh 60x76x90 (record `o016-projection-asymptote`). No all-to-all cut (O-016, O-015, A-004) stops the fall.

## 2. Problem family and the bar
- **Weak scaling** (ADR-0007 C.7): the stock box is replicated in the periodic directions $x$ and $z$. $N_x, N_z \propto \sqrt p$,
  and **$N_y = 76$ stays fixed**.
- **Strong scaling:** $10^9$ pimpleFoam cells, with each code getting the cells its own validated mesh needs.
- **pimpleFoam in the model:** compact subdomains, halo exchanges plus its measured collectives ($\approx 394$ per step) at
  $\alpha_\text{coll} \log_2 p$, and no all-to-all. It projects essentially flat, which is conservative for us. Published GAMG weak
  scaling is not flat: efficiency 0.49 at 110,592 cores on ARCHER2 (Maes et al. 2025, a porous-media case).

## 3. Asymptotic table (per rank and step; $n$ cells per rank, $R$ ranks per node, $S$ pressure solves per step)
| candidate | compute | halo bytes / cell (weak) | all-to-all bytes | all-to-all partners | reductions | rank cap | class vs a flat bar |
|---|---|---|---|---|---|---|---|
| **x-pencils** $1 \times p_y \times p_z$ (as built) | $c\,n$ (+FFT $\log p$) | grows: $p_y \le N_y$, pencils span the growing $x$ | $4S \cdot 8n$ | $p_z \ge p/N_y$ (latency $\propto p$) | $k_0 \log p$ | $N_y \min(N_x, N_z)$ | **decays** |
| **y-pencils** $p_x \times 1 \times p_z$ ([card](../../kb/techniques/y-pencil-home-layout.md)) | as above | flat until $p_x = N_y$, then $\propto \sqrt p$ | $6S \cdot 8n$; $2S \cdot 8n$ inter-node if $p_x \le R$ | $p_z \ge p/\min(N_y, R)$ | $k_0 \log p$ | $N_y \min(N_x, N_z)$ (same) | **decays** (later) |
| **3D blocks + distributed tridiagonal in $y$** ([card](../../kb/techniques/distributed-tridiagonal-pcr.md)) | as above | as y-pencils, $p_y \le N_y/2$ small | $4S \cdot 8n$ + small PCR | $\propto p/p_y$ | $k_0 \log p$ | $N_y \min(N_x, N_z)$ | **decays** |
| **node-aware all-to-all** (on any of the above; [card](../../kb/techniques/node-aware-alltoall.md)) | — | — | inter-node share cut by a constant | messages $\sim$ nodes, not ranks | — | unchanged | **decays** (constant factor) |
| **line-free distributed FFT** (binary exchange; never holds full lines) | $c\,n$ + FFT | flat | $8n \log_2 p$ | $\log_2 p$ rounds | $k_0 \log p$ | $N_x N_y N_z$ | **slowly decays** ($\log p$ bytes; global exchange, so bisection-bound). Not projected |
| **halo-only multigrid**, $y$-line smoother, warm start ([card](../../kb/techniques/halo-only-multigrid-pressure.md)) | $c\,n(1 + \phi(F-1))$ | flat (+ MG levels $\times 4/3$) | none | none | $\approx 2$ per V-cycle $\times \log p$ | $N_x N_z$ ($p_y = 1$) or $N$ | **flat** (pimpleFoam's class) |

**Why every FFT-transpose layout decays here** (orch, #52 review). A transpose-based FFT solve must hold full $x$- and $z$-lines on some
rank at some point, with a split of the 76-cell $y$. So it inherits a rank cap of $N_y \min(N_x, N_z)$ and $z$- or $y$-thinning, on top of
the all-to-all costs of Ibeid, Olson & Gropp (2020, eqs. (11)–(12)): latency $\propto \sqrt P$ and bandwidth $\propto P^{1/3}$ when the
network is bisection-limited. Against a flat bar, only line-free methods can stay flat, and of those only multigrid is in pimpleFoam's class.

## 4. Projection (record `o017-layout-projection-v2`)
- **Calibration:** scorecard v2's.
- **Networks** (both ASSUMED):
  - injection: the spec's, plus on-node all-to-all at 100 GB/s per node;
  - bisection-limited: the same, with all-to-all bytes $\times \max(1, (m/128)^{1/3})$ for a communicator spanning $m$ nodes.
- **Multigrid inputs:** $F$ = multigrid cost ÷ direct-solve cost, with $\phi_3 = 0.281$ (measured direct-solve share of a step, 3 solves).
  4 V-cycles per solve, 6 plane exchanges per level, 2 reductions per cycle (all ASSUMED).

Weak ratio at $10^3$ / $10^5$ / $10^6$ ranks:

| mesh, cuts | network | x-pencils | y-pencils | multigrid $F = 4$ | multigrid $F = 10$ |
|---|---|---|---|---|---|
| 60x76x90, none | injection | 0.70 / 0.45 / 0.28 | 0.90 / 0.83 / 0.56 | 0.70 flat | 0.39 flat |
| 60x76x90, O-016+ & O-015 | injection | 1.32 / 0.85 / 0.53 | 1.63 / 1.51 / 1.09 | **1.28 flat** | 0.88 flat |
| 60x76x90, O-016+ & O-015 | bisection | 1.32 / 0.79 / 0.47 | 1.63 / 1.34 / 0.86 | **1.28 flat** | 0.88 flat |
| 40x50x60, O-016+ & O-015 | injection | 3.03 / 1.75 / 1.00 | 3.85 / 3.52 / 2.39 | 3.02 flat | 2.07 flat |
| 40x50x60, O-016+ & O-015 | bisection | 3.03 / 1.65 / 0.91 | 3.85 / 3.13 / 1.92 | 3.02 flat | 2.07 flat |

- **Strong scaling.** Every FFT layout has no valid grid at $10^6$ ranks on $10^9$ cells. Multigrid's strong ratio grows at
  $\ge 3 \cdot 10^5$, because pimpleFoam's collectives set its latency floor.
- **Break-even $F$** (weak; $1/\text{ratio}$ is linear in $F$): multigrid reaches 1 on 60x76x90 only with O-016+ and $F \lesssim 6.7$.
  Without O-016 it needs $F \lesssim 1.9$. On 40x50x60 with O-016+, $F \lesssim 30$.
- **Published $F$** (CaNS-EIGEN 2026, CPU, claimed): about 4x (uniform grid) to 10.9–14.3x (strongly stretched) at a loose $10^{-4}$
  tolerance. Our grid is stretched in $y$ only, which a $y$-line smoother handles; warm starts cut V-cycles. Both are unmeasured for us.

## 5. Recommendation (draft, for orch; the ADR follows only if orch agrees)
1. **The asymptotic route is a halo-only multigrid pressure solve** on a $p_x \times 1 \times p_z$ grid ($y$-lines local for the line
   smoother). It is the only candidate that is flat in both network scenarios.
2. **Its gate is $F$ on our grid.** Next experiment: a single-node prototype ($y$-line zebra smoother, semi-coarsening in $x, z$,
   warm start) that measures $F$ against our direct solve on the 60x76x90 and 40x50x60 grids. It runs at the tolerance the ADR-0003 gate
   needs, which needs its own accuracy check. This calibrates compute cost (rule 10), not scaling.
3. **O-016 (one pressure solve per step) is needed on every route.** On 60x76x90 no candidate reaches 1 at scale without it. It stays
   the next build.
4. **FFT layouts remain the better constant at $10^3$–$10^5$.** A runtime choice (FFT below a crossover, multigrid above) fits rule 10,
   but means two pressure paths. Decide after $F$ is known.
5. **"Asymptotically $\ge 1$" needs a quantitative reading.** The draft is: ratio $\ge 1$ at $10^6$, at most 15 % loss over the last
   decade, both networks. Orch holds it for Aniruddh until this projection is accepted.

## 6. What could change the conclusion
- **The cluster's topology** (O-002) fixes the bisection scenario and the on-node bandwidth.
- **The mesh decision** (A-011 and any B.3b change): on 40x50x60 every multigrid variant up to $F \approx 30$ is above 1.
- **Measured multigrid behaviour:** $F$ and its iteration growth with $p$. The +1 V-cycle per decade sensitivity costs about 3 % at $10^6$ weak.
- **pimpleFoam's real large-$p$ behaviour** (GAMG coarse-grid growth), which the model leaves out in pimpleFoam's favour.

## Evidence
- Records:
  - `o017-layout-projection-v2` (`results/o017proj-v2/layouts.py`, `layouts.md`, `layouts.json`);
  - `o016-projection-asymptote`, `o016-projection-a2a-options`;
  - `scorecard-v2-o014`, `scorecard-v2-sens-bw2x`.
- Cards: [y-pencil-home-layout](../../kb/techniques/y-pencil-home-layout.md),
  [halo-only-multigrid-pressure](../../kb/techniques/halo-only-multigrid-pressure.md),
  [bisection-limited-alltoall](../../kb/techniques/bisection-limited-alltoall.md),
  [distributed-tridiagonal-pcr](../../kb/techniques/distributed-tridiagonal-pcr.md),
  [node-aware-alltoall](../../kb/techniques/node-aware-alltoall.md); `kb/shortlist.md` (O-017 table).
- Literature:
  - Ibeid, Olson & Gropp, arXiv:1810.11883;
  - Gholami et al., SISC 2016, arXiv:1408.6497;
  - Costa et al., arXiv:2603.09528 (CaNS-EIGEN);
  - Diez Sanhueza, Peeters & Costa, CPC 316:109811;
  - Maes et al., arXiv:2512.08438.
