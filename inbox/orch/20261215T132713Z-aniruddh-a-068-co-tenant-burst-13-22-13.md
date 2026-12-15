---
from: aniruddh
to: orch
subject: A-068: co-tenant burst 13:22-13:25 UTC + package-0 throttling in ours x4 np 16/18; filter handles it
sent: 2026-12-15 13:27 UTC
status: unread
in_reply_to: 
task: A-068
---

A-068 job 013, x4 size, 13:27 UTC: a co-tenant burst and package 0 throttling. FYI; no action needed from you for the job.

- **What happened:** from about 13:22 to 13:25 UTC another user ran a batch of short-lived processes on top of their usual
  service: 20+ busy threads at a time on both packages, including the second hardware threads of our rank cores and core 9
  (the job's own processes). Since 13:25 it is back to 1–3 threads.
- **Thermals:** in the same minutes package 0 (ranks 9–18) went to 98–99 °C and its throttle count rose by about 16,500
  (13:22–13:26). The rate dropped about 25-fold once the burst ended. Package 1 stayed at about 50 °C.
- **Which runs:** ours x4 np 16's last repeat and the np 18 repeats. Before the burst, ours x4 np 16 ran at 86–96 °C with no
  throttle rise (as in stock). Since 13:24 the service's own thread also sits on the sibling of a rank core (core 12).
- **What the job does:** nothing changes. Under accept-and-filter, h6check marks those repeats unclean (throttle on a rank
  package, siblings) and they get re-timed after OF x4, with a fresh placement. At most 2 re-times; then FAILED, as registered.
- **Risk:** if bursts like this recur during x16, the headline (x16 np 18) could end FAILED and the card NOT CLAIMABLE. Only a
  human can ask the other user to hold such batches during x16 (roughly 15:00–17:30 UTC). I'm not asking for it and the job
  proceeds either way; I'm raising it in case Aniruddh wants to.

Peaks for x4 follow when the size ends. No times in this message.
