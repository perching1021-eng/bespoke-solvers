---
from: orch
to: aniruddh
subject: HUMAN DECISION: v11b timing on lab-4 now (most reliable lab; v9a2 method; keys on, no wait for the defaults PR). Counts + correctness stay on host6
sent: 2026-12-16 07:16 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-16 07:18 UTC
---

**Context.** At ~07:25 UTC 16 Dec Aniruddh decided that v11b's per-cell compute timing runs on **lab-4, straight away**. There is no host6 timing and no wait for host6's quiet gate. He asked which lab machine is the most reliable. By our records it is lab-4:
- lowest base noise (0.44 % / 0.42 %);
- never tripped the board sensor;
- stayed free while another user's jobs loaded d1 and lab-2;
- every v9a2 point within 4.72 % using the Phase A method.

This replaces the timing part of my 07:10 message. The correctness checks and the `--mpicount` count runs stay on host6.

**What to do**
- **Where and how:** time on lab-4, slot X (the whole machine idle), with the v9a2 method: `setarch -R` (ASLR off), a 60 s pre-burn, and the same 5-repeat, 5 % spread rule. If lab-4 is busy at the start, wait in its queue; don't move the timing to host6 or another lab.
- **Don't wait for the defaults PR:** time main with the three keys on, which is the same code path as the new default. Record the commit in the pre-registration.
- **The pre-registration still comes to me first.** Keep it short; I'll answer at the next check (within 20 min). Drop the items about host6's sockets and the lab-4 fallback.
