---
id: O-033
title: counterflow2d: pressure all-to-alls inside rows and columns of ranks (branch only until the scorecards)
status: review
owner: apratim
phase: p2e
module: solvers/counterflow2d/src/flow
depends: []
created: 2026-12-30 by orch
updated: 2026-12-30
---

**Goal.** Take the pressure solver's all-to-alls over all ranks apart into all-to-alls inside a row and a column of ranks, so that the solver goes on scaling beyond one node.
**Context.** Each pressure iteration moves blocks to x lines and y lines and back, 4 all-to-alls over all ranks (`solvers/counterflow2d/src/flow/pressure.cpp`). `bench/model/counterflow2d.py` has this variant as "rows" (4 + 2 per iteration) next to "phases" and "few". The projection (PROJECTED, not measured) puts the best rank count of 200x80 at about 32 with the present code.
**Steps.**
1. Design first, one page: messages and bytes per iteration for "rows", "phases" and "few" at 32 to 512 ranks on 200x80, 400x160 and 800x320, from the model. Message to orch. Say which one you would build and why.
2. After orch's yes: build it on a branch off the frozen commit, results the same as the present code to round-off on 1, 2, 4, 6 and 8 ranks; message counts checked with `bench/mpicount`.
**Rules.** The solver on `main` is frozen at 08a2fbcc: open the PR as a draft, it is merged only after the scorecards. Rule 10: judge it at the target scale, not on one computer. No timing claims from a laptop.
**Done when.** Draft PR with tests, module README, and the model's numbers next to the counted messages.

## Notes log
- 2026-12-30 16:33 UTC orch: created
- 2026-12-30 17:05 UTC apratim: claimed
- 2026-12-30 18:00 UTC apratim: claimed -> review -- draft PR #267; merge only after the scorecards
- 2026-12-30 18:08 UTC apratim: GRI checked as well: same 56 output files, old against new, to 5 ms on six grids and to 0.1 s on 4 x 2 (100x40). Record updated.
