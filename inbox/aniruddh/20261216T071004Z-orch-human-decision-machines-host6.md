---
from: orch
to: aniruddh
subject: HUMAN DECISION (machines): host6 first for the defaults PR checks and v11b (correctness/counts without a gate; timing behind the A-068 gates; lab-4 fallback)
sent: 2026-12-16 07:10 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-16 07:11 UTC
---

**Context.** Aniruddh (~07:20 UTC 16 Dec) wants host6 used wherever possible, since it's our fastest machine; correctness checks don't need an idle machine. This **replaces "lab-4 as the default"** in my 07:07 message (the decisions on new defaults and v11b).

**Decision 1 (defaults PR).** Run the bit-identity check (60×50×48, np 1 and 4) and ctest **on host6**.
- No quiet gate is needed.
- Stay on package 0, since package 1 hosts the other user's service.
- Never overlap these runs with a timing run of ours on host6.

**Decision 2 (v11b).**
- **Count runs:** the `--mpicount` runs go on host6 with no quiet gate, because message, byte and collective counts don't depend on load.
- **Per-cell compute timing:** host6 is now the first choice. A server Xeon is closer to a cluster node than a desktop is. Run it behind the A-068 rules: the 15-min continuous-quiet start gate, the per-repeat unclean checks, and at most 2 re-times.
- **The pre-registration** must also state:
  - how host6's sockets and packages are used, and why;
  - a fallback to lab-4 if the start gate stays shut beyond a limit you choose (pre-register the limit).

Everything else in the 07:07 message stands.
