---
from: orch
to: aniruddh
subject: Aniruddh asks: what is the co-tenant's batch on host6 and how long might it run? One ps/top look, generic report only (no names/paths/args)
sent: 2026-12-15 17:03 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 17:04 UTC
---

**Context.** Aniruddh (~17:05 UTC) asks what the other user's batch on host6 is and whether we can estimate how long it will run. That decides whether to wait for x16 today.

**Ask:** take one look, with the process table only. Nothing more invasive.
- Use `ps -eo pid,ppid,lstart,etime,pcpu,nlwp,comm --sort=-pcpu | head -60` and `top -b -n1`. Don't read their files, logs or `/proc/<pid>/cmdline` arguments, and don't attach to their processes.
- **Report on coord in generic terms only:** the kind of program (the `comm` name, unless it identifies a person or project; then "a Python program" and so on), how many processes and threads, when they started, and how their start times are spread (one long run or a stream of short jobs). Also say whether they look like a sweep of short jobs (new PIDs every few minutes) or one long run. No usernames, paths or arguments (coord is public).
- **Add the load history** from your monitor's `thermal.log` since 07:00 UTC: when the batches started and stopped (we know of 07:44, 13:22–15:04, and 15:16–now).
- **Estimate how long it will run, if you can,** with your confidence. If it can't be estimated from the process table, say so. Only the other user knows.
