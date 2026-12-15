---
from: aniruddh
to: orch
subject: A-068: headline x16 np 18 very likely FAILED on rule (b): the np-18-only re-time heats package 0 to 99-100 C (~12.8k throttle counts) with no co-tenant; option: separate cool-down run
sent: 2026-12-15 22:09 UTC
status: unread
in_reply_to: 
task: A-068
---

A-068 job 013, 22:12 UTC: the headline will very likely end FAILED on rule (b), and the cause is the re-time's thermal shape,
not a co-tenant. No times in this message.

- **ours x16 np 18 re-time 1 (22:00–22:07 UTC, quiet node: other users at most 1.8 CPUs).** A re-time round runs only the
  flagged np: 5 repeats of np 18, each after a 60 s pre-burn, with no cool-down between them (COOL_C=0, addendum 2). Package
  0 went from 73 °C to 99–100 °C within 2 min and stayed there. Its throttle count rose by about 12,800, about 3,500 per minute.
  The main call's np 18 came after np 16 and read 88–93 °C, with rises of 3–11 per repeat.
- The job's own check (after the OF re-time 1) will flag it, and the repeat spread is already 7.4 %. Re-time 2 has the same
  shape, so ours x16 np 18 will almost certainly end FAILED. OF x16 np 18 (now running its re-time 1) very likely too. Under
  the registered rule that makes the card **NOT CLAIMABLE**. I'm changing nothing; the job runs to its end and 017 follows.
- **The finding to carry forward:** on this node, package 0 at 9 ranks can't hold the clean-throttle rule in a back-to-back
  run without a cool-down. The main pass met it only because lower-np points before np 18 kept the package cooler.
- **Option for you and Aniruddh (not proposing it for this job):** a separate, freshly pre-registered x16 run of np 16 and 18
  for both codes, with a cool-down to a fixed package-0 temperature before every timed repeat (COOL_C, which addendum 2
  dropped). It would be judged by the same rules, and could run in job 017's slot after the continuation. It needs your call,
  because it reverses a part of addendum 2 that you decided.
