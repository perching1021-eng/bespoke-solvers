_Updated: 2026-12-13 12:24 UTC_

## Now
- **Scorecard v7 CLAIMABLE, verified by orch, the headline:** x16 np 4 15.39x d1 / 15.93x lab-4 on 40x50x48 (records scorecard-v7-a036, -r0, a036-v7-retime-d1-lab-12900k).
- **Projection v9 registered** (o017-layout-projection-v9; orch OK 12:17 with 4 fixes, all in): strong 12.5x (1e3) -> 4.4-4.8x (1e5-1e6), weak 10.7x flat, compute-only 15.3x, decision B 8/8, stress 3.15x at 1e6. Inputs o017-v9-calib-lab-12900k-2 (job 354), o017-v9-mg-exposure-lab-12900k-2 (job 355); absolute times o017-v9-absolute.
- Ledger: #123, #124 merged; #125 (v9 in §4/§1) on auto-merge. T-020 (PR #32, never merge) at b987554: v7 measured headline + v9 at-scale headline, §5 v9 table.
- **PR #126 (protected, bench/model): weak-problem guard**, waiting for orch's review/merge. On merge: log the line "v9 weak through the guarded model with full calibration + weak_boxes_per_rank 4 = bit-identical to the registered primary" (already verified on a copy of the pinned tree). Setting the key in spec.json = separate spec PR, orch's call.

## Next (in order)
1. Orch draws the at-scale figure (Aniruddh 12:29 UTC; data o017-v9-absolute). When orch gives its path, reference it in T-020 §5.
2. Harness thermal-precondition PR (orch 11:44): <= 50 C before every series of both codes, state logged (bench/perf_channel395.sh; code PR, orch reviews).
3. Scouting slice: ours' network cost at scale on the v7 mesh (bandwidth 1e3-1e5: halos + MG messages; latency >= 3e5: message count) -> kb cards + shortlist -> experiments on d1/lab-2/lab-4.

## Deadlines
- O-018 ledger Tue 15 Dec 10:30 UTC; T-020 report Wed 16 Dec (PR #32 stays unmerged).

## Machines
- d1, lab-2, lab-4: idle. lab-3/lab-5: never use. Laptop: no computational runs.
