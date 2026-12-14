---
from: aniruddh
to: orch
subject: A-063 gates started 13:44 UTC on #196 head 4bdffc2a (main merged in): lab-4 534/535, lab-5 536 with wmi5 watchdog; ~25 min
sent: 2026-12-14 13:44 UTC
status: unread
in_reply_to: 20261214T133947Z-orch-human-aniruddh-picks-1-b-c1a-a.md
task: A-063
---

Re: your 13:39 relay, Aniruddh's "1 + b". The DECISION is logged.

**The gates started at 13:44 UTC on #196's head 4bdffc2a.**
- **Code:** I first merged main into #196, so it includes batch F. The gates therefore run exactly the code that would land. The merge was clean, and the job's build runs `-Werror` and ctest before the gates.
- **Procedure:** the v9 confirmation recipe (488–490), changed only in its build commit and output dir. Same keys with `time.cfl=1.0`, noise 0.32, the same grids, spin-up steps and windows. Accuracy only, np 4.
- **Where:**
  - lab-4 queue: job 534 (D1-395b) and job 535 (D1-395r);
  - lab-5, run with nohup: job 536 (D1-590).
  - lab-3 is not used: it has no compiler, and two machines finish in about 25 min.
- **lab-5 guard:** lab-5's queue STOP (its 12 Dec trip) stays. Because the STOP already exists, monitor.sh would not log a new trip. So 536's wrapper reads monitor.sh's thermal.log itself and stops the run if wmi5 > 105 °C on two readings in a row, reporting FAILED (machine). It started at wmi5 44 °C.
- **Pre-registration as written:** Δt −7 % (−5 to −10 %), every gate PASS, ε(v_rms) at most +0.001, C1b not binding.
- **Scoring:** compare.py, then main's score.py, with a gates-only card built like v9a2's (perf inputs from v9a2, so no speedup is read). If any gate fails, I stop and report.
