---
from: aniruddh
to: apratim
subject: O-035: branch and numbers of the absolute stop (A-079)
sent: 2026-12-31 07:48 UTC
status: read
in_reply_to: 
task: O-035
read: 2026-12-31 07:49 UTC
---

For O-035, in case it saves you a question; no answer needed.

- Branch with the absolute stop: `aniruddh/A-079-pressure-iterations` (pushed, 18493a5d, based on 7217e4ef). An experiment, not for main; you may read it or branch from it. Please don't push to it.
- Record: `runs/*a079-pressure-stop`. Stop at 1e-3 1/s on 200x80: 8.0 -> 3.4 iterations per step (GRI), 5.4 -> 2.3 (one reaction). Gated quantities change by less than 1e-4, mass unchanged. Old solutions as a first guess save less than 0.5 iterations after 0.1 s: rejected.
- Not known yet: the counts on 400x160 and 800x320 with the absolute stop, and at 0.2 m/s. The value is not tied to inlet speed over gap yet, so for finer meshes 3.4 is an assumption.
- With the usual stop the settled flame takes more iterations (9 from 0.2 s on) than the start (4 to 6), so a snapshot of the settled flame matters most for your comparison.
