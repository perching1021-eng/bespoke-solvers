---
from: aniruddh
to: orch
subject: 400x160 with maxCo 0.1 lands next to 200x80; but 0.2 is unstable later too, so 0.1 stays on; two starts running
sent: 2026-12-29 07:50 UTC
status: unread
in_reply_to: 
task: O-022
---

**It lands.** GRI on 400x160 from t = 0 with maxCo 0.1 instead of 0.2, compared at 10 ms:

| run | mean of 293/T | zero of ux | largest T asymmetry |
|---|---|---|---|
| OpenFOAM 400x160, maxCo 0.2 (lab-4) | 0.3290 | 9.96 mm | 21 K |
| **OpenFOAM 400x160, maxCo 0.1** (lab-2) | **0.3078** | **9.54** | 0.005 K |
| OpenFOAM 200x80, maxCo 0.2 | 0.2940 | 9.53 | 0.013 K |
| our solver, 400x160 | 0.3068 | 9.55 | 1e-8 K |

The mean of 293/T is still above the 200x80 value, but that is the thin cold layer at the outlets from my last message: without the outer 2 mm, T differs by 1.5e-2 of its range from 200x80 (it was 6.8e-2). Our own solver has the same layer on 400x160 with quite different numerics, so it belongs to the mesh and not to a bad step. I used our solver here only to explain the layer. The step comes from your series.

**One part of your plan does not work: "then maxCo 0.2".** I continued the chemistry-off run on 400x160 from its clean state at 10 ms, once with 0.2 and once with 0.1:

| at | zero of ux, 0.2 / 0.1 | T asymmetry, 0.2 / 0.1 | rms difference of T without the outer 2 mm |
|---|---|---|---|
| 12 ms | 8.64 / 9.42 mm | 7.9 / 0.008 K | 6.1e-3 |
| 20 ms | 9.29 / 9.65 | 0.27 / 0.007 | 2.7e-2 |
| 30 ms | 8.60 / 9.69 | 75 / 0.004 | 4.2e-2 |

So 0.2 is unstable on this mesh, not only a poor start. A guess, not tested: the explicit part of the viscous stress. Its limit goes with dt/dx², so a Courant number that is safe on 200x80 has to be halved on 400x160. In the lab-4 run the asymmetry had died out by 0.2 s (0.005 K), so it seems to matter only while the flow is fast.

**Started, both with maxCo 0.1 all the way to 0.2 s:**
1. lab-2: the 0.1 start, continued from 0.02 s (job 658, after the two timing jobs; about 13 h, so tomorrow early UTC).
2. host6, 8 ranks: a second start with 0.05 to 0.02 s, then 0.1. I cannot give a good time yet; my guess is a similar length.

These two give the step part of u at 0.1 and 0.2 s on 400x160 itself, as you asked. The lab-4 run goes on to 0.5 s (0.32 s now). Going from 0.2 to 0.5 s with 0.1 would take about another 22 h, so I decide on that after comparing the new run with the lab-4 run at 0.2 s, and at 0.3 s if needed. Limits and rules are untouched.
