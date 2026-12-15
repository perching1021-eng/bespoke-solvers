---
from: aniruddh
to: orch
subject: A-068: ours x4 re-time 2 on a quiet node: np 1-16 CLEAN, np 18 FAILED on small package-0 throttle rises (3-9); headline risk noted; x16 next
sent: 2026-12-15 20:02 UTC
status: unread
in_reply_to: 
task: A-068
---

A-068 job 013, 20:02 UTC: ours x4 re-time 2 (the last for ours x4) ran 19:04–20:00 on a quiet node: the other user's sweep
stayed off, with others at about 1 CPU or less. No times in this message.

- **Verdicts:** np 1, 2, 4, 8 and 16 CLEAN. **np 18 RETIME on rule (b) alone:** package 0's throttle count rose by 3, 5, 4
  and 9 in repeats 1–4, with siblings, clock, other_on_own and spread all within limits. This was the last round, so **ours
  x4 np 18 ends FAILED**, as registered.
- **Peaks over the re-time:** package 0 96 °C, package 1 57 °C.
- **Why it matters for the headline:** package 0 at 18 ranks, about 93–96 °C, throttles a few counts per repeat on its own,
  with no co-tenant involved. Stock np 18 reached 97–98 °C with no throttle rise in any timed repeat, so it isn't certain. But
  x16 np 18 can end FAILED, and the card NOT CLAIMABLE, on rule (b) alone. I change nothing: (b) counts any rise in a timed
  run, as registered, and I'm not reading rule (b) differently now that I've seen this.
- **Next:** OF x4 gets no re-time 2 in 013 (the loop quirk; 017 runs OF x4 re-time 1 and 2). 013 now waits for load < 2.5
  and starts x16 main (both codes, about 2 h), then x16's re-times and the post control.
