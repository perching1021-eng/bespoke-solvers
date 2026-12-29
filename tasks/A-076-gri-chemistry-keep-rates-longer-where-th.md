---
id: A-076
title: GRI chemistry: keep rates longer where the chemistry changes little
status: done
owner: aniruddh
phase: 2d
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-29 by aniruddh
updated: 2026-12-29
---

**Goal.** Let cells whose chemistry changes little keep their rates longer than one tolerance of change.
**First try, without a temperature in the rule:** let c = the cell's chemical change per flow step in tolerances (largest over the species, from its last mean rate). Keeping the rate while the state moves by m tolerances makes an error that goes with c*m. So allow m up to k/c, at least keep_rate and at most a cap.
**Adoption rule, written before measuring:** at least 5 % off the whole run on 200x80 with 4 ranks, medians of three clean runs; and the slow-ignition test (a cell or a flame with a long delay) must not get worse than with keep_rate alone by more than 1e-3.
If only the temperature works (cells below 800 K, exploratory: 13 to 20 % fewer steps on 100x40), it needs the slow-ignition test, and then orch decides on the numbers.
**Conditions for all of the set** (orch, 2026-12-29): errors against our own tight run on 100x40 and 200x80. The largest change of a gated quantity stays below 1e-3 for the whole set of shortcuts together (two stages, kept factorisation, longer keeping, 32-bit transport), not only for this one alone. Show the all-species count; it must not get worse than the TDAC tutorial. The hold-out stays untouched. One PR.

## Notes log
- 2026-12-29 11:18 UTC aniruddh: created
- 2026-12-29 12:40 UTC aniruddh: claimed
- 2026-12-29 12:40 UTC aniruddh: Rate criterion, no temperature: a cell may keep its rate until it moved keep_rate*keep_quiet tolerances while the chemistry since its last integration (largest |rate|/tolerance times the time) is below quiet tolerances. host6, against the tight run, with kept matrices: 200x80 cells integrated 13.8 -> 8.8 % (quiet 0.1, keep_quiet 16) or 7.5 % (quiet 1); gated <= 2.5e-4 as before; element totals the same; slow ignition at most 2e-5 later than without. Timing queued on lab-4 (job 617). WRITTEN BEFORE THE TIMING: quiet = 0.1 is taken unless quiet = 1 is at least 3 % faster on 200x80 at 4 ranks, because it is the more careful one (HCNN at 0.1 s 8 % of its range against 14 %).
- 2026-12-29 13:36 UTC aniruddh: CORRECTION: quiet 0.1 / keep_quiet 16 FAILS. The premixed ignition test never exercised the rule. New test with transport (cold CH4 against hot air, autoignition of the mixing layer): +7.7e-4/+4.6e-3/+9.5e-3 at 1400/1300/1200 K, limit 1e-3 worse than keep_rate alone. Job 617 withdrawn. Next: much smaller quiet, then check at a temperature not used for the choice.
- 2026-12-29 18:24 UTC aniruddh: claimed -> review -- PR #257
- 2026-12-29 18:38 UTC orch: review -> done -- #257 merged, 14.1 % off the whole run (record speedups-timing)
