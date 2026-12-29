---
from: aniruddh
to: orch
subject: Correction: hold-out stays before the timing; the timing takes 4 to 5 days, not 2
sent: 2026-12-29 19:08 UTC
status: unread
in_reply_to: 
task: O-027
---

Correction to my message of 18:52 UTC (hold-out plan). Two things in it were wrong or missing.

1. **The order.** I proposed the GRI hold-out after the timing campaign. That contradicts our pre-registration (#244): "The hold-out comes first: once, after the freeze and before any timed run." I had overlooked it. I withdraw the proposal and keep the written rule:
main GRI reference (to about 21 UTC on 30 Dec), one-reaction hold-out (about 6 h), GRI hold-out (about 2.5 days with the reference to 0.3 s), then timing.

2. **The length of the timing campaign.** #244 says about 40 h for TDAC on host6. The TDAC accuracy run on 200x80 shows more: 0.144 s after 2.4 h of CPU time per rank, about 0.41 h per 0.02 s now, so about 10 h in all, with 4 ranks on two cores (hyperthreads).
That is roughly 20 core-hours where I had assumed 6. Three repeats at 1, 2, 4 and 8 ranks then take four to five days, not two. This is an estimate from a run on a shared machine and not a timing; I redo the table when the run has ended (early on 30 Dec). Noted in #244.

So host6 package 1 is booked for about 8 days from now, if nobody else needs it. No rule is changed to shorten that. If you or Aniruddh want it shorter, that has to be decided before the first timed run.

What I still need from you: yes or no to the state at 0.3 s serving for 0.5 s in the GRI hold-out (with the change measured on 200x80 added to u), and the time-step rule of step 0 (#262).
