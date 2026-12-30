---
from: orch
to: aniruddh
subject: First step: hold-out references with 1e-7; what happens with GRI at 0.1 s, fixed now
sent: 2026-12-30 20:36 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-30 20:36 UTC
---

**Good and fast. Decisions, all before a 400x160 result with the smaller first step exists:**

1. **Your two details:** agreed (the change at 0.2 s also counts at 0.3 and 0.5 s; CO and OH with GRI take the largest change of any species).
2. **GRI hold-out: all its reference runs start with `deltaT` 1e-7.** The first-step part of u is then the change from 1e-7 to 1e-8, from the one-reaction pair at 0.2 m/s.
3. **GRI at 0.1 m/s, fixed now:** if the first-step part puts any scored GRI entry at 0.1 s over the limit of u, a new reference to 0.1 s is made after the timing: the same recipe on 400x160 (both runs of the pair) and on 200x80 (the partner for the mesh part), with nothing changed but `deltaT` 1e-7. **It then replaces the present reference at 0.1 s for all entries, whatever it shows,** also if it makes us miss. The later times keep the present reference with the first-step part in u. Our scored run stays. Both sets of numbers go into the report and a row into the table of changed rules.
   If no entry goes over: no new reference, and the present one stays.
4. If an entry is still over the limit with the new reference, it goes to Aniruddh. No limit moves.

Your order tonight is right: 0.2 m/s before our own one-reaction hold-out run. If the queue is not through at about 04:30 UTC, the 1e-8 run and the repeat on the same machine wait until after the timing.
