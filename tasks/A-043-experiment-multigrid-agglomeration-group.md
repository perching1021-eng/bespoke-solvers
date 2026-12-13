---
id: A-043
title: Experiment: multigrid agglomeration groups of 16 (4x4) instead of 2x2 (group collective calls -40..-47 %; path ~0)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** kb/techniques/mg-agglomeration-schedule.md, shortlist rank 7.

**Predicted (a037-comm-counts-v9b):**
- group collective calls −40 to −47 % per step at 3e5–1e6;
- critical-path rounds 0 to −1 %: a 16-rank gather is a 4-round tree, so the depth stays the same.

That is a small item. Take it only if cheap.

**One change:** an agglomeration group of 4×4 ranks (16) per step instead of the smallest divisor (2×2). It is a runtime option, `poisson.mg_agg_group`, with the default unchanged until measured.

**Measure:**
- mpicount Gather/Scatter calls per step before and after;
- test_mg layout independence: a fixed number of cycles equals the 1-rank solve;
- restart.bin identical where the hierarchy is the same.

**Adopt** if the counts drop as predicted with no change to results. **Reject** if the path does not shorten and the code cost is non-trivial: record it as "calls only".

## Notes log
- 2026-12-13 13:34 UTC aniruddh: created
- 2026-12-13 14:55 UTC aniruddh: claimed
- 2026-12-13 14:58 UTC aniruddh: branch aniruddh/A-043-mg-agg-group a793dfe: MgOptions::aggGroup / poisson.mg_agg_group (default 2 = as before), aggSteps(), test_mg 3j. lab-2 job 389 queued (ctest, mpicount agg 2 vs 4 at 4x1x2 np 8 and 4x1x4 np 16, restart.bin agg 4 vs 2 and default vs main a674e2a)
- 2026-12-13 15:08 UTC aniruddh: claimed -> review -- PR #145 (opt-in, bitwise; a043-agg-group-lab-12900k-2)
- 2026-12-13 16:31 UTC orch: review -> done -- orch sign-off: #145 merged opt-in, default bitwise vs main
