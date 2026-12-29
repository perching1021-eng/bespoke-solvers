# Fewer transport stages where the gas is cold (multirate stabilised Runge-Kutta)

- **Category:** 3 (time integration)
- **Kind:** technique
- **Evidence level:** claimed (paper [1] read up to the middle of its Section 5; its later experiments not read; [2, 3] from search summaries). Stage count of our flame: measured (record `multirate-stage-count`)
- **Novelty:** recent; not seen applied to a flame in this search
- **Status:** idea, for `counterflow2d`, after the freeze
- **Predicted gain:** about 6 % of the run on one rank with GRI on 200x80 in 64 bits, less with 32-bit stages (A-077), so probably below the 5 % needed. Basis: transport is 27 of 134 s (raw log `x200-1r-*-s2-*` of record `o029-two-stages`),
  and the paper's cost formula makes it about 1.4 times cheaper for our flame (below). More on finer meshes, where transport has more stages.

## Idea
The number of RKL2 stages is set by the largest diffusivity in the domain, and it grows like $\sqrt{\Delta t\,D/\Delta x^2}$. At constant pressure $D$ grows roughly like $T^{1.7}$, so gas at 293 K needs about a fifth of the stages of gas at 2000 K.
Today every cell gets the stages of the hottest one. A multirate method gives the stiff part of the domain more stages than the rest [1]. Related: partitioned methods that choose the stages of diffusion and of the other terms
separately [2, 3].

## What the paper gives [1]
- **It is first order only** (Theorem 4.6). A second-order version is not in the part that was read. Our transport stages are second order (RKL2), so the published method would be a step back in accuracy.
- The stiff part is replaced by its average over a short auxiliary problem of length $\eta$, solved with $m$ inner stages in each of the $s$ outer stages (Eqs. 2.2 to 2.4). $s$ follows from the slow part's largest eigenvalue $\rho_S$ and $m$ from the ratio
  $r = \rho_F/\rho_S$. With $\eta$ 10 % below the bound the paper's 2x2 test is slightly unstable.
- **Cost against one method for all cells**, in evaluations (Eq. 3.13), with $c_F$ the stiff part's share of the cost: $\sqrt{1+r}\,/\,(1 + c_F(\sqrt{1+3r}-1))$. For $r = 10$: 1.40 at $c_F = 0.3$, 1.17 at 0.4, 1.01 at 0.5. The method is made for local mesh refinement, where $r$ is
  far larger.
- For our flame: strips of 10 columns need 0.50 of the stages on average (record `multirate-stage-count`). If the cold strips need about 0.3 of the hot ones' stages, $r \approx 11$ and the hot strips are about 30 % of the domain (ESTIMATE). So about 1.4.
- It splits by unknown (rows of the matrix), and conservation at the interface is not discussed. **Our idea instead:** split by face. The fluxes through hot faces are the fast part, all others the slow part. Every flux then enters both of its cells in the same
  evaluation, so each part conserves mass and elements by itself. Not tested.

## When it applies (preconditions)
- Explicit stabilised stages, a large spread of the diffusivity in space, and large connected regions with the small one.
- Transport must be a sizeable share of the time. On finer meshes it is: 11 stages on 200x80, 32 on 1600x640 (PROJECTED, A-078).

## Costs and risks
- The interface between the regions: the flux must be the same from both sides, or species and elements are no longer conserved. The element totals (limit 0.2 %) would show it.
- Load balance: blocks in hot gas get more work, on top of the chemistry that already sits there.
- Order 2 must be kept, and the flame's balance between transport and chemistry with it (see [balanced-splitting](balanced-splitting.md)).

## Where seen
Papers only, see below.

## How to measure it in our code
1. Without any new scheme: the number of stages each block would need by itself against the global number. **Done:** 0.49 to 0.55 from 0.05 s on (record `multirate-stage-count`; the limit was 0.70).
2. A one-dimensional prototype with the split by face. It must reach second order, or its error must be shown to stay below $10^{-4}$ in the gated quantities. Without either, reject.

## Used in our solvers
No.

## References
1. A. Abdulle, G. Rosilho de Souza, Explicit stabilized multirate method for stiff differential equations, Math. Comp. (2022), <https://www.ams.org/journals/mcom/0000-000-00/S0025-5718-2022-03753-4>.
2. A class of flexible and efficient partitioned Runge-Kutta-Chebyshev methods for some time-dependent partial differential equations, arXiv 2509.14847 (2025), <https://arxiv.org/abs/2509.14847>.
3. A. Abdulle, G. Vilmart, PIROCK: a partitioned implicit-explicit method for diffusion-advection-reaction problems,
   <https://infoscience.epfl.ch/record/182184/files/paper_pirock_abd_vil.pdf>.
