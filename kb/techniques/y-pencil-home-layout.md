# y-pencil home layout ($p_x \times 1 \times p_z$) with node-local $x$ transposes

- **Category:** 5, 1
- **Kind:** technique
- **Evidence level:** claimed (the transpose sequence is the standard 2D-pencil one: 2DECOMP&FFT, AccFFT, CaNS; our counts below are derived on paper, not measured)
- **Novelty:** established (2D pencil FFT solvers with the inhomogeneous direction local are common, e.g. CaNS's $z$-aligned default, Diez Sanhueza et al. 2025 §2.2.2)
- **Status:** idea (O-017 candidate 1)
- **Predicted gain for channel395:** constant factors only, not the asymptotic class. Corrected 2026-12-12 after orch's #52 review.
  - **Same cap as x-pencils.** The transpose plan needs $p_x \le \min(N_y, N_z)$ and $p_z \le N_x$, so the rank cap is
    $N_y \min(N_x, N_z)$, the same as for x-pencils.
  - **Halo grows again in weak scaling.** Once $p_x$ reaches $N_y$, the subdomains thin in $z$, and the halo per cell grows like $\sqrt p$.
  - **Gain at moderate $p$.** A node-local $x$ communicator cuts the inter-node all-to-all bytes, giving a better ratio at
    $10^3$–$10^5$ than x-pencils (record `o017-layout-projection-v2`).
  - **Decay at the top end.** It decays at $10^5$–$10^6$ like every transpose layout on this problem. PROJECTED only.

## Idea
Today each rank holds full $x$ lines ($1 \times p_y \times p_z$, ADR-0006). The pencils span the whole, growing $x$ length while $N_y$
stays fixed, so in weak scaling they get thinner: halo bytes per cell grow like $p^{1/4}$, and the $z$ communicator has $p/p_y \ge p/N_y$
members.

Instead, let each rank own full **wall-normal** columns: a block $(N_x/p_x) \times N_y \times (N_z/p_z)$. Rank $(i,j)$ of the
$p_x \times p_z$ grid has an $x$-communicator (fixed $j$, size $p_x$) and a $z$-communicator (fixed $i$, size $p_z$). One pressure solve:

1. $y$-home $\to$ $x$-pencils: all-to-all in the $x$-comm (rank gets full $x$, $y$-range $i$, $z$-range $j$); FFT in $x$.
2. $x \to z$-pencils: all-to-all in the $z$-comm (rank gets full $z$, $y$-range $i$, $x$-range $j$); FFT in $z$.
3. $z \to y$-pencils: all-to-all in the $x$-comm (rank gets full $y$, $x$-range $j$, $z$-range $i$); Thomas in $y$, locally.
4. The same three transposes in reverse.

That is **6 all-to-alls per solve** (4 in the $x$-comm, 2 in the $z$-comm), against 4 for the $x$-pencil home. If $p_x \le R$ (ranks per
node) and ranks are ordered $x$-fastest, the 4 $x$-comm transposes stay inside a node, and only **2 per solve cross the network**.

The momentum step needs halos in $x$ and $z$ only ($y$ is local, walls at both ends). A wall-normal implicit diffusion solve would also be
local, but our step is not viscous-limited (shortlist, O-012 note: $\nu \Delta t / \Delta y_1^2 \approx 0.07$), so that buys nothing here.

## When it applies (preconditions)
One inhomogeneous direction with a direct (Thomas) solve, and two periodic FFT directions; true for channel395. The transpose plan needs
$p_x \le \min(N_y, N_z)$ and $p_z \le N_x$. The node-local trick needs $p_x \le R$ as well.

## Expected gain and why
Per rank and step, with $n$ cells per rank, $S$ pressure solves per step (3 now, 1 with O-016) and pairwise `Alltoallv`:

| term | $x$-pencil (as built) | $y$-pencil ($p_x \le \min(N_y, N_z)$, $p_z \le N_x$), $x$-comm node-local if $p_x \le R$ |
|---|---|---|
| halo bytes per cell, weak | grows ($p_y \le N_y$, pencils span the growing $x$) | flat until $p_x = N_y$, then $\propto \sqrt p$ (thins in $z$) |
| inter-node all-to-all bytes per solve | $4 \cdot 8n$ (2 if the $y$-comm is node-local) | $2 \cdot 8n$ |
| inter-node partners per call | $p_z \ge p/N_y$ | $p_z \ge p/\min(N_y, R)$ |
| bisection-limited bandwidth term | $\propto n\,p^{1/3}$ | $\propto n\,p^{1/3}$ |
| rank cap | $N_y \min(N_x, N_z)$ | $N_y \min(N_x, N_z)$ (the same) |

The layout keeps one communicator node-local and halves the inter-node bytes compared with x-pencils whose two communicators both cross
nodes, so it projects better at $10^3$–$10^5$. It does **not** escape the $N_y$-tied cap or the thinning. That is general on this problem
(orch, #52 review): any transpose-based FFT pressure solve must hold full $x$- and $z$-lines on some rank at some point, with a split
involving the 76-cell $y$. **Every FFT-transpose layout** therefore inherits a rank cap of $N_y \min(N_x, N_z)$ and $z$- or $y$-thinning,
on top of the all-to-all scaling of Ibeid, Olson & Gropp (2020, eqs. (11)–(12)). Only line-free methods can be asymptotically flat here:
a halo-only multigrid ([halo-only-multigrid-pressure](halo-only-multigrid-pressure.md)), or a distributed FFT that never assembles full lines.

## Costs and risks
A rewrite of the decomposition, halo plan and Poisson transposes: about 5–10 agent-days, Phase 2. Numerically identical (a direct
solve), so no accuracy risk. 6 transposes per solve instead of 4 means more on-node copying; worth it only where inter-node bytes or
halo growth dominate.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| CaNS (Diez Sanhueza et al. 2025, §2.2.2) | not read | starts from wall-normal-aligned pencils "since this minimizes the number of collective communications when solving the momentum equation with implicit diffusion" |
| 2DECOMP&FFT, AccFFT | not read | row/column all-to-all pencil transposes (AccFFT paper §2) |

## How to measure it in our code
Projection first (O-017): a `decomp: "y-pencil"` option in `bench/model/geometry.py` with this exact transpose plan, the halo plan
without $y$ faces, and node-local accounting for the $x$-comm. A laptop timing only checks the on-node copy cost.

## Used in our solvers
Not yet.

## References
- H. Ibeid, L. Olson, W. Gropp, "FFT, FMM, and multigrid on the road to exascale", arXiv:1810.11883 (2020), §4.1.3, eqs. (11)–(12).
- R. Diez Sanhueza, J. Peeters, P. Costa, CPC 316 (2025) 109811, arXiv:2502.06296, §2.2.2.
- A. Gholami et al., "FFT, FMM, or multigrid?", SISC 38 (2016), arXiv:1408.6497, §2.1 (pencil transposes, cost $O(N/\sigma(p))$ with $\sigma$ the bisection bandwidth).
