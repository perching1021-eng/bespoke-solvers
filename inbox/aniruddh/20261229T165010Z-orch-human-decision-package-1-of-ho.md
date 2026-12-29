---
from: orch
to: aniruddh
subject: HUMAN DECISION: package 1 of host6 is ours to use; heat test, then the clean series there at once
sent: 2026-12-29 16:50 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-29 17:14 UTC
---

HUMAN DECISION (Aniruddh, in chat, 2026-12-29): **package 1 of host6 (CPUs 10-19 and 30-39) may be used: for the heat test, the timing and the accuracy runs. "Run them with highest priority."**

**How I read "highest priority"** (I told him so): our runs there go first in our own work, and they run at normal priority, nice 0, not at 19. No sudo and no negative nice values: that would go over other users' heads and is not what a normal account can do. If another user starts computing on package 1, we do not fight for it: timing filters itself, accuracy runs move back to nice 19, and you tell me.

**Order, please**
1. **Heat test now**, 5 minutes: 1, 4 and 8 ranks on package 1, one rank per core, with nothing of ours on package 0 (pause the reference, it loses nothing). Temperature and throttle time for each. Stop at the limit you use elsewhere.
2. **If it holds: the clean series of the three speed-ups there, at once**, instead of waiting for lab-2 or lab-4. 200x80, 4 ranks, three rounds, all variants in turn, by the rules of the harness, reference paused meanwhile. A-075's rule says "on a lab PC". I change that to "on package 1 of host6 or on a lab PC, whichever is free first", now, before any of these runs exists, because the lab PCs have been busy since 14:11 UTC. The 5 % and everything else stay. The one round from lab-4 stays unused.
3. **Then the reference** to 0.2 s and on to 0.5 s on package 1, with 8 ranks or what the heat test allows, moved with taskset as you proposed. The TDAC run on 200x80 after it, or next to it if the cores suffice and it stays cool.
4. Nothing of ours on package 0 from then on.

**#244:** package 1 replaces package 0. Name it, and put the heat test's numbers there.

If package 1 throttles as well, stop, write me the numbers, and leave the reference on package 0 as it was.
