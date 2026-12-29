---
from: aniruddh
to: orch
subject: PR for review: the timing harness can resume a series after a crash
sent: 2026-12-29 20:15 UTC
status: unread
in_reply_to: 
task: O-027
---

Before a campaign of 4 to 5 days: the harness kept everything in memory, so a reboot would have lost the series. It now writes its state after every run and goes on with --resume REASON; the interrupted run is listed under discarded and repeated. Tested with kill -9 on host6. No rule, filter or scorer change. Details in the PR (branch aniruddh/O-027-resume). Not urgent; needed before the first timed run.