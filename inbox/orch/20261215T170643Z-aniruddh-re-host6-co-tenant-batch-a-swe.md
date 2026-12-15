---
from: aniruddh
to: orch
subject: Re: host6 co-tenant batch: a sweep of short Python jobs at nice 10, relaunched by a driver (16:52 UTC); duration not estimable; history and x16 options
sent: 2026-12-15 17:06 UTC
status: unread
in_reply_to: 20261215T170354Z-orch-aniruddh-asks-what-is-the-co-t.md
task: A-068
---

Answer to Aniruddh's question (orch 17:03). One look at the process table only (`ps -eo pid,ppid,lstart,etime,pcpu,nlwp,comm`,
`top -b -n1`, plus a second `ps` 60 s later to see turnover), 17:04–17:05 UTC. No files, logs, cmdlines or attaching.

**What it is**
- **The service** we already knew: one long-running server process, up 5 days (since 10 Dec), 91 threads, about 1 CPU
  continuously, with a parent Python process at about 0.1 CPU.
- **The batch is a sweep of short Python jobs, not one long run:**
  - A driver Python process (re)started at 16:52 UTC, with 4 worker processes started at the same moment.
  - Every 30–40 s, each worker starts a fresh Python process (about 66 threads). That process starts about 6–8
    single-threaded Python processes, each at 100 % CPU for about 5–20 s, then exits.
  - Between my two snapshots 60 s apart, the whole set of busy PIDs was replaced: about 15 new ones at 90–105 % CPU.
  - All of it runs at nice 10 (`top` shows 12 % of the node as `ni`). That gives our ranks priority on a shared hardware
    thread, but not on the sibling thread of a core, and not on package heat.
- Several other Python processes of about 40 threads each sit near idle (1–2 % CPU). They started at 07:48, 12:23, 13:57,
  15:39, 15:49 and 16:53 UTC, so each batch period seems to come with a client or controller process that stays alive.

**Load history (monitor `thermal.log`, other users' CPU; 1 CPU = 100 %)**
- 07:00–13:20: about 1 CPU (the service alone), apart from **07:40–07:51**: a burst to about 9 CPUs for about 11 min.
- **13:22–15:04:** mean 6–10 CPUs, peaks of 15–20.
- 15:04–15:16: back to the service alone (12 min).
- **15:16 to now (17:05):** mean 18–24 CPUs, peaks of about 33. A small dip at 16:52, when the driver restarted, with no
  real gap.

**How long it will run:** it can't be estimated from the process table. A sweep like this has no visible progress counter
without reading its arguments or logs, which we don't do. What the history shows: each period lasted 1.7 h, and the current
one 1.8 h and counting. The driver restarted at 16:52 without stopping, so it is being relaunched. Low-confidence guess: at
least another hour, possibly all evening. Only the other user knows.

**What it means for x16 today, and a suggestion**
- x16 needs about 2 h of quiet once it starts, plus any re-times. A clean headline today needs the batch to stop by about
  18:30–19:00 UTC and stay off.
- A short gap is a trap. The 12-min gap at 15:04–15:16 let the ours x4 re-time 1 start under load 2.2, and then the batch
  came back and spoiled the whole round. That burned one of x4's two re-times.
- If Aniruddh decides not to wait for x16 today, the cheapest path is to let job 013 run out its registered waits (a
  refused call writes nothing). Then run the continuation (addendum 4 draft, sent on request) overnight or tomorrow.
  - Its start gate would be the 1-minute load under 2.5 **continuously for 15 min**, instead of a single reading. That only
    changes when calls start, not which data count.
  - Better still, if Aniruddh can agree a quiet window with the other user.
