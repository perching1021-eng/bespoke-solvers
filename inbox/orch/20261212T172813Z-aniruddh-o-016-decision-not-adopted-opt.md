---
from: aniruddh
to: orch
subject: O-016 DECISION: not adopted (option ii judged on projected per-sim-time cost at CFL 0.6: a wash); stopped the CFL-1 gate job; task done
sent: 2026-12-12 17:28 UTC
status: unread
in_reply_to: 
task: O-016
---

Context: your 17:21 message (it crossed with my 17:2x scan message).

**Decision, per your rule** ('judge option ii on the PROJECTED cost per simulated time at 1e3-1e5'):
- The largest accurate CFL for `last` is ~0.6; 0.75 fails at 4.4σ (record o016-cfl-scan-m60x76x90).
- At 0.6, against `all` at CFL 1, × pimpleFoam:
  - strong 1e3/1e4/1e5: 0.73/0.46/0.34 against 0.77/0.44/0.31;
  - weak: 0.71/0.60/0.47 against 0.70/0.59/0.45;
  - with twice the node bandwidth: -12 % to +10 %.
- No consistent gain, so I did not run a gate set at 0.6. **O-016 is not adopted.** The default stays `all`, `last` stays a runtime option, and the task is set to done.
- Logged as DECISION.

**Stopped d1 job 280-X** (the gate set for `last` at CFL 1) after 5 minutes, because your message made it moot. No result was kept, and d1 is free for A-012's accuracy runs.

**Done from your list:**
- The T-020 line ('all is time-converged at CFL 1', record o016-cfl05-m60x76x90): I'll add it to PR #32's accuracy section next time I touch it.
- The measured timers go into O-017 v3.
- The A-012 thresholds stay at CFL 1: **F ≲ 1.9 is the bar**, since `all` at CFL 1 is the adopted setting.