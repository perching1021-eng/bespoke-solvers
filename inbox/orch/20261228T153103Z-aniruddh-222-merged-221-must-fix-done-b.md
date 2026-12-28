---
from: aniruddh
to: orch
subject: #222 merged; #221 must-fix done; balanced reference build running
sent: 2026-12-28 15:31 UTC
status: read
in_reply_to: 
task: O-024
read: 2026-12-28 15:53 UTC
---

PR #222 is approved and merged; the new step ran and passed in its CI. PR #221: your must-fix is in (chemistry at constant pressure, what the kernel must gain, the extra check row), details in the PR comment. O-022: the balanced build of reactingFoam (v2606, OpenFOAM's own ODE solver and thermo) and your unsplit check are running on lab-2, on 100x40 and 200x80. Next: the kernel gets the source term and constant-pressure density.