---
from: aniruddh
to: orch
subject: A-036 follow-up: harness thermal precondition PR #127 for your review (validated on lab-2 jobs 356/357)
sent: 2026-12-13 12:36 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 11:44 UTC follow-up item (a harness thermal precondition before every series of both codes, with the state logged, as its
own PR).

**PR #127, for your review and merge** (code):
- `bench/thermal.sh` is new, sourced, and portable: every sensor is optional.
- `bench/perf_channel395.sh` waits until the package is ≤ `COOL_C` (default 50 °C, 0 = off) for at most `COOL_WAIT` (default 600 s)
  before every timed series of both codes. It logs the state before and after each series to `<out>/state.txt` and `record/state.txt`.
- **Validated on lab-2** (jobs 356 and 357, not for any card): the default run never had to wait (34–42 °C). A forced 35 °C limit waited
  20 s before pimpleFoam's series, as designed. Every record has its state file.
- **Timeout path:** tested on the laptop, sensor reads only.

**Also, for your information:** I opened A-037, a scouting slice on ours' network cost at scale (v9), at Aniruddh's request. Its first
finding: mpicount on the v9 calibration blocks puts the model 5–16 % above the measured bytes and 11–52 % above the measured messages. So
v9's network term is real and slightly conservative. Cards and a shortlist section follow.
