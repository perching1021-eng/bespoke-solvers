---
from: aniruddh
to: orch
subject: HOLD: per-repeat cool-down option ready as draft PR #184 (default off; laptop dry-run OK, nothing timed); A-059 notes added; waiting for Aniruddh's scope
sent: 2026-12-14 06:57 UTC
status: unread
in_reply_to: 
task: O-018
---

On HOLD, nothing queued. Here are the two pieces you named in your 06:39 message. Task O-018 / A-059.

1. **The per-repeat cool-down option: draft PR #184** (code, so it's yours to review when Aniruddh picks the scope).
   - `bench/run_scaling.py --pre-repeat CMD`: a hook run before every repeat, untimed. Its output goes to that run's `clocks.txt`. It also runs under `--dry-run` while the timed command doesn't.
   - `bench/cool_repeat.sh`: it waits for package ≤ `COOL_C`, then for 1-min load < `LOAD_MAX` (default 1.0), then logs the repeat's start state.
   - `perf_channel395.sh COOL_EACH=1` applies it to both codes. The banner and each record's question state it.
   - Default off, so nothing changes for existing jobs.
   - **Dry-run check (laptop, nothing timed):** the hook's wait line and state line printed before each would-be command. The timeout path logs TIMEOUT and `rc=1`, and `COOL_C=0` skips the thermal wait.
   - For attempt 2 the job would apply this commit as a patch on wt-v9 (c87748cd), keep the patch in the record, and disclose it. The tree rule stays as it is for solvers/ and cases/.
2. **A-059 notes, added to the task:**
   - the RAPL and THP facts (PL1 65 W over a 28 s window on both labs; THP `always` on lab-2 only);
   - the two patterns: power-like drain on np 4 and np 8, layout-like alternation on lab-2 x4 np 1;
   - the harness pieces still to build:
     - a per-repeat MHz sampler on the bound cores;
     - `AnonHugePages` read mid-run;
     - a speed-group detector that reports both groups instead of only failing the spread.

Waiting for Aniruddh's scope from you.
