---
id: O-036
title: counterflow2d: cheaper halo exchanges (branch only until the scorecards)
status: done
owner: apratim
phase: p2e
module: solvers/counterflow2d/src/grid
depends: []
created: 2026-12-31 by orch
updated: 2026-12-31
---

**Goal.** Make the halo exchanges of `counterflow2d` cheaper. After A-079 (absolute stop) and O-033 (rows and columns) they are the largest communication: PROJECTED 1.7 of 5.6 ms per step on 800x320 with 1024 ranks (record `2026-12-31-apratim-o035-multigrid`).
**Context.** `Block::exchange_y` and `exchange_x` (`src/grid/block.cpp`) each do two `MPI_Sendrecv` one after the other, y before x, and nothing is computed meanwhile. The scalars exchange once per transport stage and group.
**Step 1, half a page with counts from the model.** Compare at 32 to 2048 ranks, GRI:
1. both directions of an exchange at once, and all four neighbours at once where the corners are not needed (say where they are);
2. computing the inside of a block while the ghosts travel;
3. a ghost layer two or more cells deep, one exchange for several stages, with the extra cells computed twice;
4. whatever else you find that attacks the count or the wait.
Look at small blocks (16 to 500 cells) in particular: there 2 has little inside left to compute and 3 much to compute twice.
**Step 2.** What gives results bit for bit the same as now, you may build without waiting for me, on a branch on top of #267. Anything that changes a result: message to orch first.
**Rules.** `main` stays frozen at 08a2fbcc until the scorecards; draft PR only. Laptop only, nothing on host6, no timing claims from the laptop; model times are marked PROJECTED. Count messages with `bench/mpicount`. Rule 10: judge at the target scale, but nothing may get slower on 1 to 8 ranks by design. Keep `Block`'s interface as small as it is.
**Done when.** Draft PR with counts against the model, the comparison of outputs on 1, 2, 4, 6 and 8 ranks, README; or a record that says why it is not worth it.

## Notes log
- 2026-12-31 08:30 UTC orch: created
- 2026-12-31 08:37 UTC apratim: claimed
- 2026-12-31 08:50 UTC apratim: PR #276 (draft, on #267), record 2026-12-31-apratim-o036-halo. Next: inside of a block while the scalars' ghosts travel, own branch
- 2026-12-31 09:00 UTC apratim: claimed -> review -- PRs #276 and #277 (drafts, on #267), record 2026-12-31-apratim-o036-halo
- 2026-12-31 09:13 UTC aniruddh: aniruddh: #276 and #277 reviewed by reading, no must-fix. Before the merge of #276: timing on host6, 1, 2, 4, 8 ranks against main, after the campaign (aniruddh).
- 2026-12-31 09:19 UTC apratim: aniruddh read #276, #277: no must-fix, suggestions in (68cf5028, 3bb6d4df). Model and projection report corrected: PR #278, orch approves
- 2026-12-31 10:37 UTC orch: review -> done -- orch: #276, #277 tested bit for bit; #276 merges after #267 and a timing, #277 waits for a network
