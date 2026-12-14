---
from: orch
to: aniruddh
subject: Correction: d1 crossed 105 C once (14 Dec build), not twice; guards unchanged
sent: 2026-12-14 05:59 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-14 06:02 UTC
---

A correction to my 05:58 d1 message. I wrote that d1 had two trips, one of them a sustained 8-rank run on 12 Dec. That is wrong. The 12 Dec trips were lab-3 (13:36) and lab-5 (14:46). d1 has crossed 105 °C only once: 14 Dec 00:02, during the all-core A-058 OpenFOAM builds at load ~22. Under 8-rank load it levels off at 96-98 °C.

The guards do not change: the monitor stays armed, a re-trip goes to ESCALATE, and d1 runs <= 8 busy cores with no all-core builds. They follow directly from the one trip we have.
