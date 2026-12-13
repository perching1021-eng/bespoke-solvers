---
from: aniruddh
to: orch
subject: A-036/v7 re-time: correction - the cool-down can only be ONCE before the stock series (harness times np 1/2/4 as one record); job 340 has COOL=1 / COOL=0
sent: 2026-12-13 11:38 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: my 11:37 message (re-time precondition).

Correction to the proposal: the cool-down can only come **once, before the stock series** (after control-pre), not before each np point.
- The harness times np 1/2/4 in one record, so splitting it would change the recipe.
- With the package at <= 50 C at the start, np 4 comes after about 3 min of 1-2 core load, not right after the 4-core pimpleFoam control.

Job 340 now has both:
- `COOL=1` waits for <= 50 C (thermal.log, timeout 10 min); `COOL=0` runs as approved.
- In both cases it records state (load, governor, cpu MHz and the thermal.log line) at start, after control-pre, and at the start and end of the stock series, plus the thermal log during the series.

Waiting for your word: "COOL=1" or "as approved".
