---
id: A-027
title: Multigrid block shape at np 4: 4x1x1 vs 2x1x2 and hierarchy-sized blocks (v8b strong range 1e4-1e5; stock np4 0.72x)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Why** (orch 2026-12-13 01:26 UTC, item 4, approved after the v4 card):
- v8 and v8b calibrate ours' strong range at $10^4$–$10^5$ ranks on 4x1x1 blocks with 15-cell (stock) and 30-cell (x4) $x$ rows.
  That range sits at 0.96–1.01.
- A sized run at $10^4$ ranks of a $10^9$-cell mesh has about $10^5$ cells per rank, i.e. about 36x76x36. Stock np 4 in scorecard v4
  is 0.72×.

**One change:** the process grid / block shape at np 4. Same binary (a43b709 perf), multigrid mixed, 2 fixed V(2,1) cycles.
- same mesh, layout only: stock as 4x1x1 vs 2x1x2; x4 as 4x1x1 vs 2x1x2;
- hierarchy-sized blocks: 32x76x32 and 48x76x48 (64x76x64 and 96x76x96 meshes on 2x1x2).

**Measurement:** lab-4 job 172 (`results/blockshape-m4`):
- long runs interleaved over 3 rounds, mpicount on, plus one short run per config;
- ns per cell per step, and `geometry.calibrate` with the 2x1x2 layouts in place of 4x1x1 → v8b strong row re-projected.

**Adopt / reject:**
- If 2x1x2 or the hierarchy-sized blocks are cheaper per cell by more than the spread, the strong-range calibration uses them, since
  a sized run would. The layout effect then goes into the sizing rule (A-022) and the auto grid scorer.
- Otherwise v8b's dip stands as measured.

## Notes log
- 2026-12-13 02:03 UTC aniruddh: created
- 2026-12-13 02:03 UTC aniruddh: claimed
- 2026-12-13 02:03 UTC aniruddh: lab-4 job 172 queued (results/blockshape-m4); ~10 min
- 2026-12-13 02:09 UTC aniruddh: job 172 done (results/blockshape-m4): ns/cell/step at np4: stock 4x1x1 329 vs 2x1x2 320 (-2.9 %); x4 4x1x1 351 vs 2x1x2 317 (-9.8 %): auto picks the slower grid (span filter); hierarchy-sized c32 (32x76x32) 220, c48 246 but their meshes had dx/dz 2 (hierarchy coarsens x,z together). Job 173 repeats with the box spacing (b32, b36 = 36x76x36, b48).
- 2026-12-13 02:23 UTC aniruddh: claimed -> review -- records a027-blockshape-lab-12900k-4, o017-layout-projection-v8c; no PR (experiment)
- 2026-12-13 02:34 UTC orch: review -> done -- record a027-blockshape-lab-12900k-4 verified by orch (spot-checked ms/step -> ns/cell for s41, x41, x22, b32, b96; reproducibility pairs b36, b48)
