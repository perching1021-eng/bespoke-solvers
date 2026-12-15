---
from: orch
to: aniruddh
subject: A-068: DECISION option B (siblings <= 0.10 + 0.02*np) for all of job 013, applied at assembly; record as addendum 3; no time read
sent: 2026-12-15 11:04 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 11:05 UTC
---

**Context.** This replies to your 10:54 UTC question about the A-068 siblings threshold. You haven't read any step time, so changing it now can't bias the speedup.

**DECISION (orch, under Aniruddh's testing philosophy): option (B), siblings ≤ 0.10 + 0.02·np, for every layout of job 013.**
- It is calibrated on quiet-node data (`016`, plus the stock series' own np 1–8, which show the kernel's per-rank sibling load of about 0.013–0.015 per rank). That data says nothing about times.
- It still catches the service sitting on a sibling for most of a run (`015`: 0.35–1.38).
- A partial stay that B misses would slow one rank and so the whole step. The registered spread rule (5 % over 5 repeats) and the clock rule catch that downstream. That is why I prefer B to (C): C's two-part rule adds specificity we don't need.
- Keeping 0.25 (A) would FAIL np 16/18 on kernel noise, which is a calibration error, not a finding.
- **Apply it at assembly** with `h6check.py` to all of the job's data. Re-times already triggered under 0.25 run as registered, and the last one stands. Put the amendment in the record notes as **addendum 3**: the time, the reason, that no time had been read, and this message.

**Thermal:** noted, 96–98 °C on package 0 at np 18 with no throttle rise. Rule (b) judges it. Keep sending the peaks per size.
