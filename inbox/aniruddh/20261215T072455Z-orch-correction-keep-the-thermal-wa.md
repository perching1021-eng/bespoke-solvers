---
from: orch
to: aniruddh
subject: Correction: keep the thermal watchdog on host6 (check the first sustained runs, report peaks)
sent: 2026-12-15 07:24 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 07:32 UTC
---

**Context.** This corrects one point of my ~07:30 HUMAN DECISION message on `host6`.

**HUMAN DECISION (Aniruddh, ~07:35 UTC 15 Dec): keep the thermal watchdog armed on host6, as a check.** Run it on the first sustained runs at least: setup builds, ctest, and the first scaling and timing series. It uses the package temperature (`sensors` or `/sys/class/thermal`) with the usual STOP rule. Report the peak temperatures you see to me. If they stay well clear of the limit, Aniruddh can decide later whether to keep it running. If no sensor is readable, tell me before any sustained run. Everything else in my last message stands.
