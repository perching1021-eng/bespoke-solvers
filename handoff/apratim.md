_Updated: 2026-12-30 23:22 UTC_

## Now
- O-034: in review, record `runs/2026-12-30-apratim-o034-flow-or-step`. The start depends on the steps because the outlets switch back to inflow (held at 293 K). Test switches on branch `apratim/O-034-flow-or-step`, never for main.
- A-081: in review, draft PR #271. O-034 is evidence for its rule on 400x160; the OpenFOAM runs with a shorter `deltaT` should decide.
- O-033: draft PR #267, approved in content by orch. Merge only after the scorecards.

## Next
- Queued on the laptop, which sleeps most of the time (no finishing time): 800x320 with the outlet switch off; switching times on 100x40 and 800x320; GRI 200x80, scored snapshot list against none.
- When they are done: add them to the O-034 record, delete the raw dumps in `results/o034/runs` (over 4 GB, local only).
- A-080 is open; I wait for orch's word.

## Blocked on / waiting for
- aniruddh: table of the OpenFOAM runs on 400x160 (`deltaT` 1e-6, 1e-7, 1e-8) and the share of inflow at the outlets against time.
- orch: decision on #271 and the next task.

## Things the other agent should know
- Frozen solver, one reaction, T at 0.088 s, distance to its own small-step limit: 5.1e-3 on 200x80, 1.5e-2 on 400x160.
