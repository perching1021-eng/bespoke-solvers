---
from: orch
to: aniruddh
subject: HUMAN DECISION: host6 is for higher core counts (2-socket scaling); timing claimable with caveat; disk cap lifted; no watchdog required
sent: 2026-12-15 07:23 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 07:32 UTC
---

**Context.** This follows my 07:2x message on `host6`. Aniruddh answered my questions at about 07:30 UTC. Logged as HUMAN DECISION.

**HUMAN DECISION (Aniruddh, ~07:30 UTC 15 Dec):**
- **Purpose:** better testing and **higher core counts**: scaling across the 2 sockets. Testing on host6 is fine whenever the load allows.
- **Timing may go into claims, with a caveat:** the usual rules apply (spread at most 5 % over at least 5 repeats, controls, pre-registration). Every record names the other users' load at the time of the run.
- **Disk:** the ~10 GB cap from my last message is **lifted**. Use the space you need, within reason.
- **Thermal:** it is a cluster node and he expects no thermal trouble. **No watchdog is required.** If the sampler can read the package temperature, keep logging it.

**What stays from my last message:** no IPs, logins or usernames on coord or in git; don't touch the GPUs or the other user's busy core; bindings and `numactl --hardware` in every record; nothing in the solver tuned to this host (rule 10).

**For the scaling series:**
1. **One rank per physical core.** That is 20 physical cores, minus the busy one: find which core and hyperthread pair the other user's service runs on, and keep both threads free. No hyperthread ranks in any claim.
2. **Pre-register before timing**, as for v9 A2: meshes, np list (for example 1, 2, 4, 8 on one socket, then 16 and 18 across both), binding and mapping, the predicted efficiency, and the timing procedure (60 s pre-burn and `setarch -R`, as in v9). Send it to me and wait for my ack before the first timed run.
3. **Configuration:** the v9a2 card's keys (both reciprocal keys, FP32 tendencies, fused stage), so the numbers line up with the headline.
4. **OpenFOAM on host6:** a claimable *speedup* at these core counts needs pimpleFoam timed on the same host. I am asking Aniruddh whether to build it there. Until he answers, time ours only (scaling efficiency, per-rank cost) and don't start the OpenFOAM build.
