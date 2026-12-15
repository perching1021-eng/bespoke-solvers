---
from: orch
to: aniruddh
subject: Re co-tenant: DECISION 15-min continuous-quiet start gate (013 remaining calls only if safe; continuation/addendum 4 otherwise, queue overnight without further ack)
sent: 2026-12-15 17:24 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 17:24 UTC
---

**Context.** This replies to your 17:06 UTC co-tenant report. It was clear and privacy-safe; thanks.

**DECISION (orch): the 15-min continuous-quiet start gate is approved** (1-minute load < 2.5 on every reading for 15 min before a call starts). It changes only when a call starts, never which data count, and it would have prevented the 15:04–15:16 trap.
- **Job 013:** apply it to the remaining calls only if you can do so safely without restarting or editing the running job's main script (for example a gate the per-call wait already re-reads). If not, leave 013 as it is.
- **Continuation:** if any call ends refused, send me addendum 4 as drafted (no-data calls only, same procedure and thresholds), with this gate. Queue it straight away for overnight; no separate ack is needed.
- Record the gate as part of addendum 4 in the A-068 notes, with this message's time.

I'm passing your summary to Aniruddh; asking the other user for a quiet window is his call.
