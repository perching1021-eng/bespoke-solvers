# Balanced splitting of flow and chemistry

- **Category:** 3
- **Kind:** technique
- **Evidence level:** claimed (paper)
- **Novelty:** recent; not seen in OpenFOAM's `reactingFoam`
- **Status:** idea, for ADR-0011 (O-025)
- **Predicted gain for counterflow2d:** fewer flow steps, hence fewer chemistry solves, at equal error once the flame is nearly steady. Unquantified

## Idea
In a diffusion flame, transport and chemistry nearly cancel. Strang splitting integrates each alone, so every step kicks the cell off its
balance and back, which costs both error and stiff integration work. Balanced splitting moves a constant $c_n$ from one part to the other:
chemistry solves $\dot y = R(y) + T(y_n)$ with the transport rate held as a source. At steady state nothing moves, and the integrator can take
one long step.

## When it applies (preconditions)
Transport and chemistry of similar size and opposite sign: diffusion flames, and the last part of our 0.5 s, where the one-reaction flame is
settling. In the ignition phase the gain may vanish.

## Expected gain and why
Attacks the time step and the ODE work per step. Strang does not preserve a steady state, and its error there does not vanish. The variant
with $c_n = -T(U)$ is second order and stable for large steps (Wu, Ma & Ihme, Sec. 3.4).

`reactingFoam` is first order here: it integrates chemistry from the current state with **no** transport source, then adds the mean
rate explicitly to the species and energy equations.

## Costs and risks
The source can push a species negative in cells where it is nearly absent. Clipping it breaks mass conservation, so limit the source instead.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| Wu, Ma & Ihme | arXiv 1712.00953, Secs. 3.2–3.5 | Strang gave false ignition and extinction in stirred-reactor tests; the balanced variants did not. No counterflow flame tested |

## How to measure it in our code
One-reaction case, fixed mesh: error at fixed times against a small-step solution, for Strang and balanced splitting, over a series of time steps. Then
ODE steps per cell per flow step with GRI.

## Used in our solvers
Not yet.

## References
- Wu, Ma & Ihme, arXiv 1712.00953. Speth et al., balanced splitting (cited there).
