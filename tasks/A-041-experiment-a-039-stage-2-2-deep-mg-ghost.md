---
id: A-041
title: Experiment: A-039 stage 2: 2-deep MG ghosts, one exchange per red-black pair, rhs ring (CA smoothing remainder; -43..-49 % msgs, bitwise)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** kb/techniques/communication-avoiding-mg-smoothing.md (shortlist rank 2). Stage 1 is A-039 (PR #137): interpolation into the ghosts, −10.1 % messages per step at x16 np 8.

**Predicted:** −43 to −49 % messages per step at 3e5–1e6 ranks (a037-comm-counts-v9b; per rank, the placement does not matter). Exchanges per level visit 7 → 4 in the code. Results bitwise identical by construction, with explicit-fma rounding (the A-039 lesson).

**One change:**
- 2-deep x-z ghosts on the multigrid levels;
- one exchange per red-black pair: the second colour's ring is smoothed redundantly in the ghost ring;
- the rhs is sent one column deep, in the slot that A-023's zero-phi skip leaves free.

Levels narrower than 2 cells keep 1 exchange per sweep.

**Measure:**
- test_mg bitwise against the current code, all layouts and modes (like 3g);
- solver restart.bin identical, gi on and off;
- mpicount per step before and after (40−20 steps) at x16 np 8 (2x1x4, 4x1x2);
- then a perf A/B at x16 np 4 on d1/lab-4 (thermal precondition).

**Adopt** if bitwise and messages drop as counted. **Reject** if it is not bitwise, or the extra ring flops cost more than the exchanges save at np 4–8 (the latter is noted, but at-scale counts decide).

## Notes log
- 2026-12-13 13:33 UTC aniruddh: created
- 2026-12-13 14:07 UTC aniruddh: claimed
- 2026-12-13 14:35 UTC aniruddh: claimed -> review -- PR #142 (opt-in): bitwise (5 layouts, native+generic; test_mg 3i, restart_test), Isend -30.8 %, bytes +9.5 % (x16 np 8 mpicount), +1.4/2.2 % per step on one node (lab-4 job 383); record a041-ca-smooth-opt-in; default decided by v10
- 2026-12-13 15:43 UTC orch: review -> done -- orch sign-off: merged opt-in (#142 / #140), default bitwise vs main
