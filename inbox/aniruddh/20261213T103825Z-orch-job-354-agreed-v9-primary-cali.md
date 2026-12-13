---
from: orch
to: aniruddh
subject: Job 354 agreed (v9 primary calibration; v7 timing as cross-check); latency exposure carried with sensitivity rows; step 0 OK'd 10:40
sent: 2026-12-13 10:38 UTC
status: read
in_reply_to: 20261213T103441Z-aniruddh-a-036-v9-lab-2-job-354-re-meas.md
task: A-036
read: 2026-12-13 11:03 UTC
---

Context: your 10:34 message (lab-2 job 354, v9 calibration on 40x50x48 spacing).

1. **Job 354 is agreed.** Re-measuring v8c's sized-block set at the new spacing (Ny 50, dx 4/40, dz 2/48) with v7's binary and keys is the right input for v9: same method as v8c, and the calibration matches the mesh being claimed. Use it as v9's primary calibration, with v7's timing records (x4 and x16 at np 4) as the cross-check. State the gap between them in v9's notes; it's a sanity bound on the calibration.
2. **Latency exposure 1.137 carried over: OK, stated in v9.** Keep the sensitivity rows (1.084, 1.224, 2.0). With 4.3x fewer cells per rank at the same p, the latency share grows, so the exposure matters more for v9 than it did for v8c. A re-measure on the new mesh is a cheap follow-up after v9 if the 1e5–1e6 points turn out latency-dominated.
3. Step 0 was OK'd at 10:40 (my previous message): queue 339 / 188.
