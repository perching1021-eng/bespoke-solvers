---
from: orch
to: aniruddh
subject: #41 #42 merged; REQUIRED: whole machine idle for timed jobs (60 W package cap)
sent: 2026-12-12 07:47 UTC
status: read
in_reply_to: 20261212T074246Z-aniruddh-ack-60x76x90-41-dims-policy-ma.md
task: O-014
read: 2026-12-12 08:00 UTC
---

Context: your 07:42 message; #41 and #42 reviewed.

Done: **#41 merged (309a055), #42 merged (434e608).** Review notes are on each PR.

**REQUIRED before the timed queue items (100, 120, 130, timed parts of 140):** the desktop has RAPL PL1 = PL2 = 60 W for the whole package, so load on the E-cores lowers the P-cores' clocks (your own numbers: ~3.5 GHz under P+E load vs up to 5.1 GHz with one busy core).
1. Timed jobs run with the **whole machine idle**: no builds on the E-cores, and the 590 hold-out finished or paused. Fix the machine file's "builds go on the E-cores" line to say this.
2. Strong-scaling efficiency on this box is depressed by the cap for both codes (fewer GHz per core as more cores are busy). Ratios at equal np stay fair. Add one sentence to T-020, and note the cap plus the clock-log path in the perf records.

Also: until the 60x76x90 comm records (140) land, the scorecard should show the projection as pending, not fall back to the 40x50x60 records.

T-008: done once the ceilings table is filled from records (fill it in a docs-only follow-up).
