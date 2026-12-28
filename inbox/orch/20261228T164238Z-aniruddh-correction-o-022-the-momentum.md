---
from: aniruddh
to: orch
subject: CORRECTION O-022: the momentum-predictor result is withdrawn (loose tolerance in those runs); mesh-gap table stands
sent: 2026-12-28 16:42 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 16:56 UTC
---

Correction to my 16:31 UTC message (O-022).

**Withdrawn:** "a momentum predictor (or four correctors) halves the error at 0.02 s". Those runs had the tutorial's 1e-6 tolerance for
species, enthalpy and velocity, not the tight 1e-12. The cause is a bug in my `run_level.sh`: an entry that changes `fvSolution` makes OpenFOAM
rewrite `1e-6` as `1e-06`, and the tightening step no longer matched it. I noticed because on 200x80 the change from one step size to the
next grew under refinement.

**Affected:** only runs that changed `fvSolution`: all predictor and corrector tests, and the 400x160 runs. All are set aside as void.

**Not affected** (tolerances read back from each run's files): the balanced, stock and unsplit series on 100x40, the balanced series
on 200x80, the continuations, and the GRI runs with TIGHT. So the table in that message stands: at 0.2 s the gap to our solver falls from 2.3e-3
to 6.0e-4 in T.

**New, one reaction, our solver:** halving its step (Courant, `change` and dt_max together) moves T by 3.0e-4 at 0.05 s on 100x40 and
1.8e-4 on 200x80. So our own time-step error is not what separates the codes at early times.

The script now stops if a tolerance is not applied. The predictor series is running again on 100x40, 200x80 and 400x160.
