# y-pencil home layout ($p_x \times 1 \times p_z$) with node-local $x$ transposes

- **Category:** 5, 1
- **Kind:** technique
- **Evidence level:** claimed (the transpose sequence is the standard 2D-pencil one: 2DECOMP&FFT, AccFFT, CaNS; our counts below are derived on paper, not measured)
- **Novelty:** established (2D pencil FFT solvers with the inhomogeneous direction local are common, e.g. CaNS's $z$-aligned default, Diez Sanhueza et al. 2025 §2.2.2)
- **Status:** idea (O-017 candidate 1)
- **Predicted gain for channel395:** fixes the two weak-scaling defects of our $x$-pencils: halo bytes per cell stop growing, and the
  rank cap rises from $N_y \min(N_x, N_z)$ to $N_x N_z$. It does **not** remove the all-to-all, so it still decays at very large $p$
  (latency $\propto \sqrt p$ or $p/R$, bandwidth $\propto p^{1/3}$ if the network is bisection-limited). The size of the gain at
  $10^3$–$10^6$ is for the O-017 `bench/model` projection. PROJECTED only, nothing measured.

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
One inhomogeneous direction with a direct (Thomas) solve, and two periodic FFT directions; true for channel395. The node-local trick
needs $p_x \le R$ and $N_x / p_x \ge 1$; in the ADR-0007 C.7 weak family $N_x \propto \sqrt p$, so this holds to very large $p$.

## Expected gain and why
Per rank and step, with $n$ cells per rank, $S$ pressure solves per step (3 now, 1 with O-016) and pairwise `Alltoallv`:

| term | $x$-pencil (as built) | $y$-pencil, $p_x = R$ node-local | $y$-pencil, $p_x = p_z = \sqrt p$ |
|---|---|---|---|
| halo bytes per cell, weak | $\propto p^{1/4}$ | constant | constant |
| inter-node all-to-all bytes per solve | $4 \cdot 8n$ (2 if one comm is node-local) | $2 \cdot 8n$ | $6 \cdot 8n$ |
| inter-node partners per call | $p_z \ge p/N_y$ | $p/R$ | $\sqrt p$ |
| bisection-limited bandwidth term | $\propto n\,p^{1/3}$ | $\propto n\,p^{1/3}$ | $\propto n\,p^{1/6}$ (comms span $\sqrt p$ ranks) |
| rank cap | $N_y \min(N_x, N_z)$ | $N_x N_z$ | $N_x N_z$ |

So the layout removes the halo growth and the rank cap. It halves the inter-node bytes compared with an $x$-pencil whose two
communicators both cross nodes. But **the all-to-all keeps it in the decaying class**. Asymptotically the ratio to a halo-only solver
like pimpleFoam's falls like $p^{-1/2}$ (latency) or $p^{-1/3}$ (bisection), as in Ibeid, Olson & Gropp (2020), eqs. (11)–(12).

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
