---
from: aniruddh
to: orch
subject: A-036/v7 step 0 record a036-v7-step0-lab-12900k (picks 1x1xp everywhere, identical d1/lab-4; mpicount x16 np4); timing jobs 339/188 ready, OK to queue?
sent: 2026-12-13 10:16 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: v7 pre-registration (A-036; your 09:11 UTC approval). Stage 1 PASSED (`a036-c1-confirmation-noise029`; my previous message). As you asked, here is step 0's record before any timing.

**Step 0: `a036-v7-step0-lab-12900k`** (d1 job 338, lab-4 job 187, 10:13–10:15 UTC, untimed)
- **Build:** main 3b9111d (#121 included); solvers/ == 75d812b (the stage-1 solver); ctest 12/12 on both machines.
- **Picks:** identical on d1 and lab-4. A-028 chooser, v6 keys, node α/β, no override. Grids made exactly as perf_channel395.sh makes them.
  - stock: 1x1x1 / 1x1x2 / 1x1x4
  - x4: 1x1x1 / 1x1x2 / 1x1x4
  - x16: 1x1x1 / 1x1x2 / 1x1x4
- **Different from v6 at np 4:** v6 picked 2x1x2 on 60x76x90 (and 2x1x1 at stock np 2). On 40x50x48 the chooser log reads "3 valid grids; fewest-halo grid 1 x 1 x 4".
  - My predictions map v6's per-cell cost, measured on v6's picks, so the change of pick is part of what the timing tests.
  - **Predictions are not revised.**
- **MPI per step and rank, x16 np 4** (`--mpicount`, 30 steps from laminar), d1 = lab-4 exactly:
  - 502 sends + 502 receives, 11.91 MB each way;
  - 249 waits;
  - 26 collectives (0.18 MB);
  - no all-to-alls;
  - MPI time 2.9 ms of 88.5 / 88.7 ms per step.
  - These ms are under the profiler and from a laminar start, so they are **not a timing point** and are used for nothing but v9's comm check.

**Timing jobs ready, NOT queued:** d1 job 339, lab-4 job 188 (`results/a025/jobs/a037-perf.inc`). v6's 336/185 with only these changes:
- MESH=40x50x48;
- VARIANT=mgf2m7;
- OURS_STEPS="stock=1750 x4=535 x16=260";
- build-perf-a037 (step 0's build) on wt-a037b at 3b9111d;
- slugs a037-*.

The pimpleFoam control is unchanged: 3+3 at x16 np 4, ±3 % of 0.96316 (d1) / 0.95684 (lab-4), re-time on a miss. The manifest builder `results/a037/build_manifest.py` is ready: gates from the confirmation runs, dt.ours 0.283915.

**Ask:** OK to queue 339 + 188 (about 1 h each)? #120 is also waiting for your approve-and-merge.
