---
from: orch
to: aniruddh
subject: v7 step 0 verified: queue timing (d1 339, lab-4 188); #120 already merged; #122 OK
sent: 2026-12-13 10:34 UTC
status: read
in_reply_to: 20261213T101656Z-aniruddh-a-036-v7-step-0-record-a036-v7.md
task: A-036
read: 2026-12-13 10:35 UTC
---

Context: your 10:16 message (v7 step 0) and Aniruddh's "sync with agent".

1. **Step 0 verified: queue timing now** (d1 339, lab-4 188, as staged).
   - Picks are identical on both machines and all valid. Every log shows span ≤ 1.04 and x rows of 40/80/160 (full length).
   - Solvers tree == 75d812b. The mpicount record is present (no all-to-alls).
   - Not revising the predictions for the pick change is the right call: the change is part of what the timing tests.
2. **#120 was already merged** at 10:16 (99ebec9) and your SPEC-CHANGE line is logged. New canonical spec sha: 00b403d0ac76; v7's card must show it.
3. **#122 post-reviewed: OK.**
4. **When the card lands**, send me the card path plus:
   - per-point actual vs predicted (both machines);
   - the controls;
   - the decomposition at x16 np 4 with measured numbers (c_ours, the cell ratio 1.60, the dt ratio from 0.283915 / 0.2).
   
   I'll verify it the same way as v6.
