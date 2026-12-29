# Fewer transport stages where the gas is cold (multirate stabilised Runge-Kutta)

- **Category:** 3 (time integration)
- **Kind:** technique
- **Evidence level:** claimed (search summaries only; the papers were not read, nothing measured here)
- **Novelty:** recent; not seen applied to a flame in this search
- **Status:** idea, for `counterflow2d`, after the freeze
- **Predicted gain:** at most about 8 % of the run on one rank with GRI on 200x80, by a rough bound: the scalar transport is 27 of 134 s there (raw log `x200-1r-*-s2-*` of record `o029-two-stages`), and at most some 40 % of its stages could go.
  Less once the stages run in 32 bits (A-077).

## Idea
The number of RKL2 stages is set by the largest diffusivity in the domain, and it grows like $\sqrt{\Delta t\,D/\Delta x^2}$. At constant pressure $D$ grows roughly like $T^{1.7}$, so gas at 293 K needs about a fifth of the stages of gas at 2000 K.
Today every cell gets the stages of the hottest one. A multirate method gives the stiff part of the domain more stages than the rest [1]. Related: partitioned methods that choose the stages of diffusion and of the other terms
separately [2, 3].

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
First without any new scheme: from a snapshot, the number of stages each row or block would need by itself against the global number. If the mean over the cells is above 70 % of the global number, drop the idea.

## Used in our solvers
No.

## References
1. A. Abdulle, G. Rosilho de Souza, Explicit stabilized multirate method for stiff differential equations, Math. Comp. (2022), <https://www.ams.org/journals/mcom/0000-000-00/S0025-5718-2022-03753-4>.
2. A class of flexible and efficient partitioned Runge-Kutta-Chebyshev methods for some time-dependent partial differential equations, arXiv 2509.14847 (2025), <https://arxiv.org/abs/2509.14847>.
3. A. Abdulle, G. Vilmart, PIROCK: a partitioned implicit-explicit method for diffusion-advection-reaction problems,
   <https://infoscience.epfl.ch/record/182184/files/paper_pirock_abd_vil.pdf>.
