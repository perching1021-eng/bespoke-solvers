# O-017 v9: ours' multigrid latency exposure on the v7 mesh (40×50×48 boxes), lab-2 job 355 (`aniruddh-lab-12900k-2`)

**Why.** v9 keeps v8b's exposure, 1.137, as the primary. That value was measured on 60×76×90 (lab-4 job 170, d1 job 330). Orch's terms
(10:38 UTC): re-measure it on the v7 mesh with the same recipe and show it as a sensitivity row next to v8b's 1.084, 1.224 and the 2.0
stress row.

**Recipe** (`355-X-v9expo-m2.sh` + `expo-body.inc`, unchanged from jobs 170/330; log `job-355.log`, 10:42:10–10:48:35 UTC):
- interleaved base / inj (20 µs per message) pairs over 5 rounds, np 4, run.dims auto (1x1x4, as step 0 picked);
- binary `build-a037` (e4ad257; solvers/ = 75d812b, the v7 solver), v7's keys;
- stock 'mgs' 40×50×48 at 875 steps; x16 'mgx' 160×50×192 at 260 steps. Steps are job 170's × 410400/96000;
- untimed for any card.

**Result** (`exposure.json`; exposure = extra time ÷ injected time, median round):

| point | base ms/step | inj ms/step | injected ms | exposure | rounds | p2p sends / collectives per step |
|---|---|---|---|---|---|---|
| stock (mgs) | 4.871 | 12.850 | 7.204 | **1.108** | 1.105–1.127 | 328.1 / 25.0 |
| x16 (mgx) | 86.075 | 97.156 | 10.578 | 1.048 | 1.038–1.056 | 496.7 / 25.1 |

- The stock base spread is 4.9 %, against 1.0 % for x16.
- Both are within v8b's 1.084–1.224 range. v9 keeps 1.137 as the primary, by v8b's rule (the larger stock value of the two machines);
  1.108 is a sensitivity row.
