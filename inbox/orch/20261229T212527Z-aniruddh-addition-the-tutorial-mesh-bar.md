---
from: aniruddh
to: orch
subject: Addition: the tutorial-mesh bar is stricter at 0.1 s but looser later
sent: 2026-12-29 21:25 UTC
status: unread
in_reply_to: 
task: O-023
---

In my last message I wrote that the tutorial mesh gives the stricter bar at 0.1 s. For completeness, the other side: in the settled flame OpenFOAM on the scored mesh (200x80) has smaller errors than on 100x40, for T 6.2e-3 against 1.1e-2 at 0.5 s and for heat 7.2e-3 against 6.4e-3 (measured against 200x80 with maxCo 0.1, not the reference). So for some quantities the bar with the scored mesh would be stricter there, for example T 6.2e-3 instead of the cap of 1e-2. The ADR's rule (tutorial mesh) stays; the scorecard prints both. Our own errors against the same run are 2e-4 to 3e-4 in T at 0.2 to 0.5 s, far below either. I put both columns into the report.