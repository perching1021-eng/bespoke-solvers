# O-025: feeding the mass defect back into the divergence constraint (counterflow2d)

**Accuracy only, no timing.** host6 (shared, loaded), 1 to 4 ranks. Our solver at the normal step (`courant` 0.4) unless stated. Differences are rms over the reference's range on 100x40.

**Why.** The low-Mach constraint does not conserve mass to round-off. GRI on 200x80 reached 0.202 % at 6.2 ms, over ADR-0010's gate of 0.2 %. orch: fix the scheme, not the gate.

**Change.** Each cell keeps $D$, the mass per volume its fluxes brought in and its density does not show. The next step's divergence is raised by $D/(\rho\tau)$.

**Result with $\tau$ = 1 ms** (largest mass error over all steps; then the settled one at 0.5 s)

| run | without | with | settled, without | with |
|---|---|---|---|---|
| one reaction 100x40 | 0.483 % at 4.7 ms | 0.355 % at 0.18 ms | 9.8e-5 (after 1e-3 at 0.3 s) | not run |
| one reaction 200x80 | 0.208 % at 6.3 ms | 0.170 % at 0.05 ms | -4.6e-4 | 1.8e-6 |
| one reaction 400x160 | 0.230 % at 13.9 ms | 0.097 % at 12.9 ms | (to 0.2 s: -1.4e-3 at 0.15 s) | (at 0.1 s: 2.8e-7) |
| GRI 200x80 | 0.202 % at 6.2 ms | 0.170 % at 0.05 ms | -5.0e-4 | run in progress |

So without the feedback the scored mesh of the one-reaction case would also have failed. The settled flame moves by at most 4.3e-5 (200x80, first version of the feedback).

**Two versions that did not work**
- *Decay within two steps* (share 0.5 per step) is unstable: on 200x80 the flame settles into a small cycle (heat release 2367.7 instead of 2369.8 W/m). 100x40 does not show it. A share of 0.35 and below is clean
  on 200x80, 0.25 and 0.1 on 400x160, 0.1 at twice the step on 200x80.
- *A fixed share of the defect per step* stops the solution from converging in time, because the correction grows as the step shrinks: with 0.1 per step, $T$ at 0.1 s changes by 8e-5, 5e-5, 1.4e-4, 4.1e-4
  as the step is halved four times.

**Order in time, 100x40, step halved four times, $T$ at 0.1 s:** without feedback 1.6e-4, 6.6e-5, 3.2e-5, 7.0e-6 (order 1.3, 1.1, 2.2). With $\tau$ = 1 ms 8.4e-5, 3.3e-5, 2.6e-5, 1.0e-5
(order 1.3, 0.3, 1.3). Second order shows only at the finest steps without the feedback. With it the solution converges, at about first order, from an error that is already below 1e-4.

**The start still shows at 0.1 s on fine meshes.** Eleven 400x160 runs that differ in small ways (feedback strength and form, step, a trial outlet condition), against OpenFOAM on the same mesh, $T$ at 0.1 s: nine lie
between 1.0e-3 and 3.6e-3, two at 9.3e-3 and 9.9e-3. At 0.02 and 0.05 s these two are also far off (up to 5e-2 and 2e-2). For the trial outlet condition it is known that other outlet faces turned to inflow in the first
milliseconds; for the other (share 0.25) that is likely but was not looked at. At 0.2 s the largest difference between runs is 1.5e-3. So the uncertainty at 0.1 s is larger than mesh and step refinement alone suggest.
The feedback does not bring us systematically closer to OpenFOAM, and is not claimed to.

**Pressure tolerance.** CG 1e-3 against 1e-5 on 400x160: at most 4.5e-6 in any field to 0.1 s. The mass error does not depend on it (9.57e-4 both).

**Limits.** The step series and the settled numbers in the change row come from versions of the same code that differ only in how the decay time is set (`raw/` names them). OpenFOAM: balanced build, momentum predictor, maxCo 0.0125.
