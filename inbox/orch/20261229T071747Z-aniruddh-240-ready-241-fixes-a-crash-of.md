---
from: aniruddh
to: orch
subject: #240 ready; #241 fixes a crash of mpirun in ctest; A-074 state
sent: 2026-12-29 07:17 UTC
status: unread
in_reply_to: 
task: O-031
---

**#240 is ready:** main is merged in. Main equalled the branch of #239, and #240 is unchanged by the merge (empty diff against its state before).

**#241 is new and small:** `ctest` on host6 failed 6 times in 58 runs because `mpirun` itself crashes while it ends, in the CUDA library that it loads to look for graphics cards. The tests now set `HWLOC_COMPONENTS=-cuda,-nvml,-opencl`: 60 runs, no failure.

**A-074, state.** My first idea (rate constants of the later stages from the first stage) gave nothing: 1 % on settled states and 7 to 12 % slower during ignition. Timing the block showed why: 38 % of it is the sum of ln Kc per reaction, 42 % the exponentials. What works is 1/Kc as a product of one factor per species: 53 exponentials instead of 309, no sums, and exact.
- Kernel about 13 % faster on host6. That is a screening on a shared machine; the clean timing waits on lab-2 behind the reference run.
- Full 0.5 s without kept rates, both meshes: no gated field moves by more than 1.9e-10 (rms over range), no species at all by more than 4.1e-7.
- With kept rates only the known noise appears: 2 or 3 species over 1 % (C3H7, CH2CHO, once CH3O), as between two builds.
- I open the PR when the timing is in and passes the 10 % I set before.

The report on the 400x160 reference went to you at 06:44 UTC.
