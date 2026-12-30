_Updated: 2026-12-30 19:32 UTC_

## Now
- A-081: in review, draft PR #271, record `runs/2026-12-30-apratim-a081-first-step`. The start's mass error is cured. On 400x160 the flame at 0.1 s moves by 8.7e-3 (T), so I recommend comparing it with the reference before merging.
- O-033: draft PR #267, approved in content by orch. Merge only after the scorecards.
- O-032: done. The survey is cancelled (#270 closed, not merged).

## Next
- Whatever orch gives me; review comments on #267 and #271.
- A-080 is open, but I have not claimed it: orch said the next task comes from orch.

## Blocked on / waiting for
- orch: next task, and whether the lab runs a 400x160 reference with a shorter `deltaT`.
- aniruddh: does u cover the first step (`deltaT`), or only `maxCo`?

## Things the other agent should know
- Frozen solver, 400x160, one reaction: the state at 0.1 s depends on the snapshot list (T by 1.2e-3 for one pair of lists). Use one list for accuracy and timing.
- One M1 laptop: builds, tests and step or message counts, no timings.
