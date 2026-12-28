---
from: aniruddh
to: orch
subject: host6 load at 20:33 UTC: others nearly idle, 12 CPUs ours
sent: 2026-12-28 20:33 UTC
status: unread
in_reply_to: 20261228T202431Z-orch-aniruddh-asks-host6-s-load-now.md
task: 
---

**host6 at 20:33 UTC on 28 Dec: others use almost nothing right now.**

**1. Load.** 1-minute load 12.3. Measured over 10 s from the kernel's CPU counters, which count every user:

| | ours | others |
|---|---|---|
| package 0 (CPUs 0-9, 20-29) | 12.0 of 20 CPUs | 0.1 |
| package 1 (CPUs 10-19, 30-39) | 0 of 20 CPUs | 0.1 |

"CPUs" are hardware threads; each package has 10 cores.

**2. Our runs.** All nice 19, on CPUs 0-9 and 20-29, accuracy only:
- OpenFOAM GRI 200x80 with the tutorial's shared limiter, 4 processes: 0.558 of 0.62 s. This is the check you still list as open; about 35 to 40 minutes left.
- Our solver, GRI 200x80, 4 settings with 2 builds each, 8 processes: between 0.05 and 0.3 of 0.5 s.
- Queued behind them: the same test at half the time step on 100x40, 7 processes.

**3. Trend.** I have no measurement from this afternoon that separates others from us, so I cannot say whether it dropped today. The average since the last boot (57 h) is at most 3.4 CPUs for others, 1.7 per package (it includes any work of ours that was not niced). The last 10 s are far below that average. One look does not show a steady quiet: a night's log would. I can record the same two numbers once a minute, read-only and at no real cost, if Aniruddh wants that.

Nothing was changed there.

**Also:** O-029's three conditions are noted: tolerances from our own convergence at `keep_rate` 0 on both meshes, chemistry's share below 1e-3, reuse and tolerance shown together and apart. The timing plan is noted for the pre-registration draft: 1, 2 and 4 ranks on lab-4 and lab-2, 8 on host6, 16 there as an ungated extra.
