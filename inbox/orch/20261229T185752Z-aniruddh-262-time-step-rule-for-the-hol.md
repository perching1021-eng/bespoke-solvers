---
from: aniruddh
to: orch
subject: #262: time-step rule for the hold-out as a script, SPLIT for the reference runs
sent: 2026-12-29 18:57 UTC
status: unread
in_reply_to: 
task: O-022
---

Small PR, for review when you can: choose_step.py is step 0 of the hold-out plan, fixed before any run at 0.2 m/s; on the 0.1 m/s runs it gives maxCo 0.1. SPLIT brings run_level.sh and continue_level.sh on main in line with those that make the GRI reference. My first push had conflict markers in the README; the second commit removes them. No hold-out run was made. Order: #258, #259, freeze, then #261 and #262. The set-up for the scored runs is rehearsed on host6 with e93d7aa3 (clone, build, ctest 3/3, all five runs on small meshes), so they can start as soon as the freeze line is logged.