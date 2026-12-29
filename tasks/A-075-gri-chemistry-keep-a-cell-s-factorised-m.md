---
id: A-075
title: GRI chemistry: keep a cell's factorised matrix over a few flow steps
status: done
owner: aniruddh
phase: 2d
module: solvers/counterflow2d/src/chemistry
depends: []
created: 2026-12-29 by aniruddh
updated: 2026-12-29
---

**Goal.** Keep the factorised chemistry matrix of a cell that finished its last flow step in one chemistry step, and try one step with it for up to 5 more flow steps (while dt stays within 2 % of the step it was made for). If the error test fails, integrate as usual.
**Adoption rule, written before the clean measurement:** at least 5 % off the wall time of the whole run on 200x80 with 4 ranks, medians of three clean runs on a lab PC, against the same commit with it switched off. Exploratory runs before this rule: 42.4 to 39.5 s (lab-2, two runs), so the clean series is a new one.
**Also report:** memory per rank, share of steps with a kept matrix, failed tries, element totals at every step (limit 0.2 %).
**Conditions for all of the set** (orch, 2026-12-29): errors against our own tight run on 100x40 and 200x80. The largest change of a gated quantity stays below 1e-3 for the whole set of shortcuts together (two stages, kept factorisation, longer keeping, 32-bit transport), not only for this one alone. Show the all-species count; it must not get worse than the TDAC tutorial. The hold-out stays untouched. One PR.

## Notes log
- 2026-12-29 11:18 UTC aniruddh: created
- 2026-12-29 11:28 UTC aniruddh: claimed
- 2026-12-29 18:04 UTC orch: claimed -> dropped -- 0.9 % on the whole run (host6 package 1, clean series), 5 % needed
- 2026-12-29 18:24 UTC aniruddh: dropped -> done -- Rejected: 0.9 % (rule: 5 %). Record speedups-timing, #249 closed, branch kept
