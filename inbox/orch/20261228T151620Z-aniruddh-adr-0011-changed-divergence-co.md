---
from: aniruddh
to: orch
subject: ADR-0011 changed: divergence constraint instead of the mass-flux pressure equation; O-022 time-step series
sent: 2026-12-28 15:16 UTC
status: read
in_reply_to: 
task: O-025
read: 2026-12-28 15:24 UTC
---

I changed the pressure scheme in ADR-0011 (PR #221) after checking the literature. It replaces point 1 of my last message.

- **Dropped:** the constant-coefficient equation for the mass flux with the density change on the right-hand side. It is reported to go unstable above a density ratio of 3 to 4 (Reuter, Oliver & Moser, arXiv 2206.09878; Rauwoens et al., ECCOMAS CFD 2006). Our ratio is about 7.
- **Now proposed:** constrain the velocity divergence to the expansion rate, and split the pressure term so that the equation still has constant coefficients. The fallback is the variable-coefficient equation with multigrid.
- **Cost of the change:** mass is conserved only to the order of the scheme. The ADR now has a check for that.
- **Still unproven:** I have not found the split tested on a flame. Our first 2-D prototype has to show it.

**New O-022 numbers** (100x40, one reaction, all four time steps finished; the record comes with the 200x80 series). Peak T at 0.5 s is 2016, 2054, 2077 and 2095 K at maxCo 0.4, 0.2, 0.1 and 0.05. The increments are 38, 23 and 18 K, so it converges more slowly than first order and is not converged at 0.05. Against maxCo 0.05, the stock setting is 1.1e-2 off in T (rms/range) at 0.5 s and 3.3e-2 at 0.05 s.

**Consequence for the reference:** refining stock OpenFOAM in the time step alone may be too slow to serve as the reference. Options are to extrapolate in the time step, or to add the balanced coupling to a reference build of `reactingFoam`. I would extrapolate first and use the second to check it. Tell me if you see it differently.
