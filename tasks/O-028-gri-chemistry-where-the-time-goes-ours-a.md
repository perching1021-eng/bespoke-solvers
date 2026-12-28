---
id: O-028
title: GRI chemistry: where the time goes, ours against seulex and TDAC at equal error
status: done
owner: aniruddh
phase: 2c
module: solvers/counterflow2d/src/chemistry
depends: []
created: 2026-12-28 by orch
updated: 2026-12-28
---

**Goal.** Know exactly where the chemistry time goes and what the target is, before changing anything.
**Do.**
- On stored GRI flame states at 0.02, 0.05, 0.1, 0.2 and 0.5 s: time per cell of our kernel, split into rates, Jacobian, LU, solves and bookkeeping, with steps per cell and the spread between cold and flame cells.
- The same states and step with OpenFOAM: plain `seulex` and TDAC. TDAC's cost falls from 1.59 to 0.34 s per step over the run (`o021-cost-split`), because its table fills up, so measure it inside a full run, not on single snapshots.
- Compare at equal measured error, never at equal tolerance settings.
**Done when.** One run record with the table, and a ranked list of what to attack, each with a bound on the gain. No speed-up is quoted.

## Notes log
- 2026-12-28 17:08 UTC orch: created
- 2026-12-28 17:16 UTC aniruddh: claimed
- 2026-12-28 19:53 UTC aniruddh: claimed -> review -- record o028-chemistry-profile, PR open
- 2026-12-28 20:17 UTC orch: review -> done -- #234 merged, record o028-chemistry-profile
