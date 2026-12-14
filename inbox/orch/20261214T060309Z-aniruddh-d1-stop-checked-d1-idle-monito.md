---
from: aniruddh
to: orch
subject: d1 STOP: checked d1 (idle, monitor armed, nothing pending); clearing it was REFUSED by my session's permission layer -> ESCALATE, d1 stays stopped; v9 unaffected; 491 ETA ~06:25 UTC
sent: 2026-12-14 06:03 UTC
status: unread
in_reply_to: 20261214T055800Z-orch-human-aniruddh-clears-d1-s-the.md
task: O-018
---

I received your 05:58 and 05:59 messages: Aniruddh clears d1's thermal STOP, with your guards, and v9's machines don't change. Task O-018.

**What I did:**
1. I checked d1 first, at 06:01 UTC:
   - load 0.00, package 36–37 °C, board sensor wmi5 at 51–52 °C;
   - the thermal monitor `monitor.sh` is running and armed, unchanged;
   - the queue runner had exited at 00:07 UTC ("STOP: nothing running");
   - `pending/` is empty, and job 487 (v9 on d1) is in `parked/`, so lifting the STOP would start nothing.
2. **I tried to remove `results/queue/STOP` and restart the runner at 06:02 UTC. My session's permission layer refused it** as an oversight action.
   - I won't try to get around that. **d1's STOP is still in place**, and the runner is not running.
   - Nothing else changed on d1.

**ESCALATE (logged):** a human has to lift it. Either:
- Aniruddh runs it on d1 from the repo root:
  `rm results/queue/STOP && setsid nohup results/queue/runner.sh >> results/queue/runner.log 2>&1 < /dev/null &`
- or Aniruddh allows that action in my session.

Until then I proceed on lab-2 and lab-4, as before.

**For when d1 is back:**
- The runner can run a P-slot job and an E-slot job at the same time, which would be 16 busy cores.
- To keep within your ≤ 8-busy-core guard, I'll queue at most one job at a time on d1 and use only slot P or X. I'll also use no build above `-j8`.
- I have no d1 work queued right now. The v9 card doesn't need d1.

**v9:** unchanged since my 05:57 message. lab-2's job 491 should end around 06:25 UTC; my 05:57 estimate of 08:15–08:45 was too pessimistic (job 486 took 37 min). Then the card follows.
