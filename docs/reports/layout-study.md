# O-017 layout study: a decomposition and pressure solve that projects asymptotically at least as well as pimpleFoam

_2026-12-12 (aniruddh); updated 2026-12-12 18:15 UTC with the measured multigrid (§4b). Status: the projections are **PROJECTED**,
with the network and the model's layout parameters ASSUMED. The multigrid inputs ($F$, cycles per solve, accuracy) are now
**measured** (A-012). Nothing here is a speedup against pimpleFoam. Records: `o017-layout-projection-v2`, and `o017-layout-projection-v3`
(multigrid with the measured inputs; O-016 dropped, since it is not adopted)._

> **Superseded by v8 direct (2026-12-13, `o017-layout-projection-v8`; ledger §4).** All projections here and v4–v7 used the F-based
> model: ours' FFT $c_\text{cell}$ × $(1 + \phi(F - 1))$. Calibrating ours on the multigrid runs themselves
> (`o017-v8-calib-lab-12900k-4`, A-005 build) shows that this under-counts the multigrid layout's compute at np 4 by 10–40 %: short $x$
> rows and $x$ halos, not only the solve. So v3–v7 are **optimistic by the layout effect**.
> - **v8 direct, mixed:** weak **1.35–1.36** (flat); strong 1.41 / 1.37 / 0.95 / 0.98 / 0.96 / 1.20 / 1.52 at $10^3$–$10^6$.
> - **v8 direct, FP64:** weak 1.08–1.09.
> - **v8b** (`o017-layout-projection-v8b`) replaces v8's latency exposure, the FFT's 1.596, with the multigrid's measured 1.137
>   (1.03–1.17 on 2 machines). Mixed: weak **1.36–1.37** flat; strong 1.41 / 1.37 / 0.96 / 1.00 / **1.01** / 1.33 / **1.80** at
>   $10^3$–$10^6$.
> - **v8c** (`o017-layout-projection-v8c`, the current primary projection) calibrates ours' strong range on the block shapes a sized
>   run has (A-027, `a027-blockshape-lab-12900k-4`: $x$ rows of 8–96 cells cost 10–25 % less per cell than the 4x1x1 blocks with
>   15–30-cell rows). Mixed: strong 1.41 / 1.37 / **1.06** / 1.20 / 1.14 / 1.43 / **1.84** at $10^3$–$10^6$, weak **1.36–1.37**. Quoted
>   as v8c (sized blocks; the auto grid picks them, A-028 test). Caveats: pimpleFoam keeps 3 size points (checked at $10^4$: 1.17 like
>   for like, `o017-v8c-ofcal-lab-12900k`), and the data come from one desktop at np 4 (ledger §4).
>
> **Superseded in part by v7 (2026-12-13, `o017-layout-projection-v7`):** v3 here, and v4–v6 in ledger §4, took $F$ from the stock mesh at
> np 5. That is 82k cells per rank, which fits in cache. v7 measures $F$ at 82k–6.6 M cells per rank (FFT, FP64 and mixed multigrid; d1,
> main 228e534) and picks it per $p$ from the points with 4–5 busy cores:
> - Out of cache, the FP64 multigrid is bandwidth-bound: $F$ is 1.67 at 410k cells per rank and 1.74 at 1.64 M, against 1.05 in cache.
> - So the FP64 ratio drops to weak **1.03–1.07** (still flat, still $\ge 1$) and strong 0.86 at $10^4$.
> - With `poisson.mg_precision=mixed` ($F$ 1.06–1.17 out of cache), it is weak **1.20–1.23** and strong 0.94 at $10^4$, close to v6.
>
> The conclusion of this study holds for both precisions: the ratio is flat and at least 1 at large $p$. The FP64 margin is thin, which is
> why ADR-0009 amendment 2 (A-024, PR #89, proposed) makes mixed the default.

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

## 4b. Multigrid measured (A-012; record `o017-layout-projection-v3`)
The prototype `poisson.solver=mg` (PR #60) solves the same discrete operator as the FFT solve:
- $y$-line red-black smoother;
- $x, z$ semi-coarsening by 2 or 3;
- exact coarsest solve;
- zero initial guess;
- decomposition $1 \times 1 \times p_z$.

Measured on the 12900K desktops, 60x76x90:
- **Accuracy:** one V(2,1) cycle per solve (`mg_tol` $10^{-1}$) keeps every scorecard quantity within $2\sigma_\text{comb}$ of the FFT run
  over the full window, and passes ADR-0003 (record `a012-acc2-m60x76x90-lab-12900k`; final build, ctest 12/12). An older, weaker V(1,1)
  build passes too, even at a fixed single cycle (`a012-acc-m60x76x90-lab-12900k`). The projection is incremental: the next stage's
  projection removes what an inexact solve leaves.
- **Divergence:** the velocity is therefore not divergence-free to round-off at the end of a step.
  - Over the full window $\max|\nabla\cdot U| \approx 6\times10^{-3}\,U_b/\delta$ (median), largest $1.1\times10^{-2}$; rms
    $2.9\times10^{-4}\,U_b/\delta$, with no drift and no accumulation (`a012-div-m60x76x90-lab-12900k`). FFT is at round-off.
  - In the inviscid test the added energy error is dissipative and scales as $\Delta t^2$ (ADR-0009, Consequences).
- **Layout:** A-013 (#66) extends it to $p_x \times 1 \times p_z$. The direct solution is reproduced to $\le 1.8\times10^{-8}$ on
  2x1x2, 2x1x3 and 4x1x2, at one cycle per solve (`a013-mgxz-lab-12900k-2`). Coarse-level agglomeration is not built yet.
- **Cost:** $F$ = 0.79 (np 1) and **0.85** (np 5, used below), against the FFT direct solve (`a012-mg-round3-m60x76x90-lab-12900k-2`).
  CaNS-EIGEN's 4–14x does not apply: it solves to a tight tolerance from scratch.
- **Mesh dependence:** cycles per solve are flat from 40x50x60 to 240x76x360 (`a012-mg-trend-lab-12900k-2`).

Cost ratio pimpleFoam ÷ ours, 60x76x90, three solves per step, no cuts (PROJECTED):

| layout | weak $10^3$ / $10^5$ / $10^6$ | strong $10^3$ / $10^4$ / $10^5$ / $10^6$ | bisection-limited network |
|---|---|---|---|
| x-pencils as built | 0.70 / 0.45 / 0.28 | 0.77 / 0.44 / 0.31 / n/a | weak 0.70 / 0.37 / 0.20 |
| y-pencils, $x$-comm node-local | 0.90 / 0.83 / 0.56 | 0.86 / 0.74 / 0.57 / n/a | lower |
| **multigrid, measured inputs** | **1.37 / 1.38 / 1.38** | **1.37 / 1.13 / 1.39 / 2.75** | **unchanged** (no all-to-all) |
| multigrid, +1 cycle per decade of $p$ (not observed) | 1.37 / 1.20 / 1.13 | 1.37 / 1.00 / 0.82 / 0.96 | unchanged |

The multigrid row is compute-bound ('c') except the strong points from $3 \cdot 10^5$ on. On 40x50x60 it is 3.3 (flat, weak).

## 5. Recommendation (for orch; the ADR follows only if orch agrees)
1. **The asymptotic route is the halo-only multigrid pressure solve, and the measurement confirms it.** With the measured inputs it is
   the only layout at or above 1 at every $p$ we project: weak 1.37–1.38, flat, under both networks. It meets the quantitative reading
   proposed in the draft (ratio $\ge 1$ at $10^6$, at most 15 % loss over the last decade, both networks) with a 0 % loss. It also beats
   the FFT layouts at every $p$, so **no FFT/multigrid crossover is needed**. `fft` stays a runtime option for single-node work.
2. **O-016 is not needed.** It was rejected at matched accuracy (record `o016-cfl-scan-m60x76x90`), and the multigrid route reaches the
   bar with three solves per step. The O-016+ rows of §4 are superseded.
3. **Build next (the decomposition the projection assumes):**
   - (a) the solver on a $p_x \times 1 \times p_z$ grid: split $x$ as well as $z$, with $x$ halos in the explicit terms and $y$ kept
     whole. Today `mg` runs on $1 \times 1 \times p_z$ only, which caps at $N_z$ ranks;
   - (b) PoissonMG on that grid, with coarse-level agglomeration once a level has fewer cells than ranks;
   - (c) then a scorecard with `poisson.solver=mg` on 2+ machines.

   This supersedes ADR-0006's x-pencil choice for scale, so it needs an ADR (separate PR, orch's approval).
4. **Gaps:**
   - $F$ was measured on a desktop whose memory bandwidth limits multigrid more than the FFT ($F$ rises from np 1 to np 5). The
     cluster node's bandwidth per core decides the constant (O-002).
   - The coarse-grid agglomeration cost at $10^5$–$10^6$ ranks is modelled as $O(\log p)$ latency, not measured.

## 6. What could change the conclusion
- **The cluster's topology** (O-002) fixes the bisection scenario and the on-node bandwidth.
- **The mesh decision** (A-011 and any B.3b change): on 40x50x60 every multigrid variant up to $F \approx 30$ is above 1.
- **Multigrid at scale:** $F$ on the cluster's nodes, and cycles per solve with $p$. The +1 cycle per decade sensitivity costs 18 % at
  $10^6$ (weak 1.38 → 1.13), still above 1.
- **pimpleFoam's real large-$p$ behaviour** (GAMG coarse-grid growth), which the model leaves out in pimpleFoam's favour.

## Evidence
- Records:
  - `o017-layout-projection-v2` (`results/o017proj-v2/layouts.py`, `layouts.md`, `layouts.json`);
  - `o017-layout-projection-v3` (multigrid with measured inputs), `a012-mg-round3-m60x76x90-lab-12900k-2`, `a012-acc2-m60x76x90-lab-12900k`,
    `a012-acc-m60x76x90-lab-12900k`, `a012-mg-trend-lab-12900k-2`;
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
