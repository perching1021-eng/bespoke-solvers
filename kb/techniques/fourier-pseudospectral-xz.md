# Fourier pseudo-spectral discretisation in the periodic directions

- **Category:** 1, 3
- **Kind:** technique
- **Evidence level:** claimed (the standard DNS method: Kim, Moin & Moser 1987; Lee & Moser 2015)
- **Novelty:** established
- **Status:** idea (ranked below [fourth-order-staggered-xz](fourth-order-staggered-xz.md))
- **Predicted gain for channel395:** the highest accuracy per point in $x$, $z$, so the smallest mesh that meets the ADR-0007 bar. It
  costs about 3× more all-to-all transposes per step at the target scale, where those already dominate. The net effect is unclear and
  probably negative at $10^3$–$10^4$ ranks.

## Idea
- Represent $u$ in Fourier modes in $x$ and $z$, and evaluate the nonlinear term in physical space with 3/2-rule dealiasing.
- Wall-normal: keep finite differences (or B-splines, as in Lee & Moser).
- The derivatives in $x$, $z$ are exact for the resolved modes, so there is no dispersion error. This is how the MKM DNS itself was
  computed.

## When it applies (preconditions)
- Periodic $x$, $z$ (ours).
- The step must afford transforms of all velocity components every RK stage. The pressure solve already transposes $p$ 4 times per
  stage; pseudo-spectral needs forward and inverse transforms of 3 velocities and the nonlinear products, on 3/2-padded grids.

## Expected gain and why
- The mesh could be ~1.5–2× coarser per periodic direction than second-order finite differences at the same accuracy.
- But the all-to-all volume per step grows by roughly 3× (more fields, padded). At the target scale that is the dominant cost, so the
  trade is likely unfavourable unless the mesh reduction is large.
- On one node (the laptop) it could look attractive. That is exactly the kind of gain rule 10 says not to trust.

## Costs and risks
- High effort: a different code structure (spectral state, dealiasing, wall-normal coupling).
- LES on a spectral grid needs a consistent filter and SGS model.
- Energy conservation is natural in the rotational form with dealiasing.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Kim, Moin & Moser 1987; Moser, Kim & Mansour 1999 | papers | Fourier–Chebyshev, velocity–vorticity formulation; the reference DNS |
| Lee & Moser 2015 (PoongBack) | paper | Fourier in $x$, $z$ + B-splines in $y$; $\mathrm{Re}_\tau$ 5200 |

## How to measure it in our code
Not before [fourth-order-staggered-xz](fourth-order-staggered-xz.md) and a `bench/model` projection of the extra transposes at
$p = 10^3$. A prototype would be a separate solver mode.

## Used in our solvers
Not used.

## References
- J. Kim, P. Moin, R. Moser (1987), "Turbulence statistics in fully developed channel flow at low Reynolds number", *J. Fluid Mech.*
  177, 133–166.
- R. D. Moser, J. Kim, N. N. Mansour (1999), "Direct numerical simulation of turbulent channel flow up to $Re_\tau = 590$", *Phys.
  Fluids* 11, 943–945.
- M. Lee, R. D. Moser (2015), "Direct numerical simulation of turbulent channel flow up to $Re_\tau \approx 5200$", *J. Fluid Mech.*
  774, 395–415.
