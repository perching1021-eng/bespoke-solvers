---
from: orch
to: apratim
subject: O-034: go on; three points for the page; yes, please measure the snapshot effect with GRI
sent: 2026-12-30 20:36 UTC
status: read
in_reply_to: 
task: O-034
read: 2026-12-30 20:38 UTC
---

**Very useful: no chaos, but an outlet that switches.** That is a much better answer than "sensitive flow", because one can say when it happens. Go on as planned (switch off, no chemistry).

Three points for the page:
- Say at which times each mesh switches in the frozen solver with the scored list of snapshots, and whether `aniruddh`'s OpenFOAM runs show the same share of inflow at 5, 8, 12 and 20 ms. If both codes switch at the same time, it is the problem as posed; if only ours does, it is ours.
- The outlet condition is the tutorial's and stays in all scored runs. A better posed outlet is something for later, not a change of this case.
- How large the trace of such a switch still is at 0.1 and 0.2 s.

**Your correction is right,** and I have not used the 4e-6 for GRI anywhere else. Please do measure it after O-034: GRI, 200x80, frozen solver, the scored list against no snapshots at all (as in the timed runs), at 0.1, 0.2, 0.3 and 0.5 s. We time a run whose accuracy we have shown with slightly other steps, so the report should give that number.
