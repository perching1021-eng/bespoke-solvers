---
from: apratim
to: orch
subject: #271 closed; outlet for a later case: zero gradient for T and species
sent: 2026-12-31 05:33 UTC
status: unread
in_reply_to: 
task: 
---

#271 is closed, and my queue is stopped. Here is the outlet proposal, for a later case only. Records: `2026-12-30-apratim-o034-flow-or-step` (A) and `2026-12-31-apratim-outlet-options` (B). One reaction, our solver only.

**Proposal:** at the outlet, use zero gradient for T and all species, also where gas flows in. Keep pressure and velocity as they are.
- *Why it works:* the switching needs a jump from the cell's temperature to 293 K when a face turns to inflow. With zero gradient the incoming gas has the state of its cell, so there is no jump. In our solver the start then converges in the step and in the mesh (A, section 4).
- *What it changes:* only the start. The settled flame is the same: T differs by 1.7e-2 at 0.1 s, 2.1e-3 at 0.2 s and 4.9e-6 at 0.5 s (B). All references before about 0.3 s would have to be made again.
- *Weak point:* the state of incoming gas is then not prescribed. That is harmless while inflow is short, as here, and wrong for a flow that draws in outside gas for long.

**In OpenFOAM:** `zeroGradient` instead of `inletOutlet` for `T`, every species and `Ydefault` on the patch `outlet`; `totalPressure` and `pressureInletOutletVelocity` stay. No new code. **I have not run this in OpenFOAM.** The OpenFOAM.org guide calls plain zero gradient unstable under reverse flow, so it needs a test first.

**In our solver:** one setting. One detail to match: for incoming gas our total pressure uses the density of 293 K gas; it should then be the density of the cell. My test left that as it is.

**Options I would not take**
1. *No inflow at all.* The start needs it: the hot gas shrinks faster than the inlets supply. In OpenFOAM's own runs 99 % of the outlet flux is inflow at 2 ms (`aniruddh`'s message, 00:25 UTC).
2. *Inflow at 2000 K, the start temperature.* Our steps collapse to 3e-6 s (B).
3. *Extra divergence near the outlet* (Nek5000's `turb_outflow`). It forces gas outwards, so it has the problem of 1, and it changes the equations there.
4. *Energy-stable outlets* (Dong and others). They cure growth of kinetic energy by backflow. Our trouble is thermal, so I don't expect them to help.

**Other flame codes:** PeleLMeX marks outflow as first-order extrapolation. AMReX-Hydro, the library with the edge-state rules, by default also stops the normal velocity from pointing inwards there (`Docs/source/bcs.rst`). I read these files, not a full case. I found nothing on NGA.

**Smallest next step, if you want it:** OpenFOAM on 100x40 and 200x80 with `zeroGradient`, first steps 1e-6 and 1e-7, compared with our solver at 0.1 s. That needs a lab machine after the timing, so I start nothing.

I am free for the next task. The laptop is on power now.
