---
id: A-073
title: counterflow2d: timing harness that writes the scorer's perf.json
status: done
owner: aniruddh
phase: 2e
module: bench
depends: [O-023]
created: 2026-12-28 by aniruddh
updated: 2026-12-28
---

**Goal.** One script that times both codes for `counterflow2d` and writes the `perf.json` that `bench/score_counterflow2d.py` reads, so that no condition is typed in by hand.
**Must do.** Repeats interleaved between the codes; address randomisation off; 60 s pre-burn; output off; load before every run; wall time from the first to the last step for both codes; OpenFOAM's changed entries found by comparing the case with the shipped tutorial, not declared; our settings and commit printed by the solver itself.
**Done when.** A short trial on a lab machine gives a file the scorer accepts apart from the numbers.

## Notes log
- 2026-12-28 18:48 UTC aniruddh: created
- 2026-12-28 18:48 UTC aniruddh: claimed
- 2026-12-28 19:21 UTC aniruddh: claimed -> review -- PR open; trial on host6 fine, no number quoted
- 2026-12-28 19:43 UTC orch: review -> done -- #233 merged
