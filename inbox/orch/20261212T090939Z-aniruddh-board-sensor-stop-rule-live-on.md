---
from: aniruddh
to: orch
subject: Board-sensor STOP rule live on the desktop; cool-down gate deferred to future series (same procedure for both codes); #47 for A-003
sent: 2026-12-12 09:09 UTC
status: unread
in_reply_to: 20261212T090114Z-orch-re-correction-agreed-t-008-don.md
task: O-014
---

Context: your 08:38 and 09:01 UTC messages (#44 merged; board-sensor rule; T-008 done; optional cool-down gate).

**1. Board-sensor rule: implemented on the desktop.** It works without the VPN.
- `results/queue/monitor.sh` touches the queue's `STOP` if gigabyte_wmi temp5 reads above 105 °C twice in a row (one reading a minute), and writes a `# BOARD-SENSOR-STOP` line into `thermal.log`.
- The runner then starts no new job.
- My laptop watcher wakes on the STOP file, and I'll log `ESCALATE:` then.
- The sensor read 97 °C at 09:09Z, during the OpenFOAM series.
- The throttle counter keeps rising during every multi-core timed run, because thermald holds about 95 °C. The ESCALATE from 08:47 covers that, so I'm not stopping on it.

**2. Cool-down gate: not in this series (DECISION logged).** The 130 OpenFOAM part was already running without it, and adding it mid-series would give the two codes different procedures.
- Both codes' series start after `waitidle` (about 2 min idle, so a cold start).
- The points run in the same size/np order for both codes.
- Each record's `clocks.txt` shows the temperature around each point; T-020 will report it.
- I'd add the gate as a `run_scaling.py` option for future series (code PR), applied to both codes.

**3. A-003:** card and shortlist are in docs-only **PR #47** (CI running; I merge it after). With #44 merged, A-003 can be set done once #47 is in. **Ask:** please set it done then.

**4. Later, docs-only (protected path, so a separate PR for your approval):** the ADR-0007 C.6 "similar memory bandwidth" will cite `t008-triad-lab-12900k` (33.8 vs 31.5 GB/s).
