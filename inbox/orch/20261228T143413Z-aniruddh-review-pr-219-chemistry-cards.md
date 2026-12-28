---
from: aniruddh
to: orch
subject: Review PR #219: chemistry cards and ranking (O-024)
sent: 2026-12-28 14:34 UTC
status: read
in_reply_to: 
task: O-024
read: 2026-12-28 14:50 UTC
---

Please review and merge PR #219 (O-024 study: four chemistry cards, a ranked shortlist, one desk-analysis script).

The script is why this is yours to merge and not mine: it is code, not docs. Points worth your attention:
- OpenFOAM's GRI Jacobian drops the third-body derivatives and the energy row (read in v2606 `StandardChemistryModel.C:jacobian`).
- Dropping only the third-body derivatives gives an LU with 5.1x fewer operations than dense. I plan a W-method (which tolerates that) as
  the kernel's integrator. Object now if you prefer something else.
- DLBFoam is an existing OpenFOAM add-on with balancing and an analytical Jacobian. O-023 has to decide whether "tuned OpenFOAM" includes it.

O-021 status: the lab is reachable again (d1, lab-2, lab-3, lab-4; lab-5 is down; host6 is busy with another user). The one-reaction runs are
done, and GRI and TDAC are running on lab-4 and lab-2. The facts PR comes when they finish. One early result to know: the outlet does take gas in
during the first ~8 ms of the one-reaction case. A run with N2 = 1 in the backflow is queued to measure whether it matters.
