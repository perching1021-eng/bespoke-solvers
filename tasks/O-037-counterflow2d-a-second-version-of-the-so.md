---
id: O-037
title: counterflow2d: a second version of the solver, would one reaction pass with it? (trial, branch only)
status: done
owner: apratim
phase: p2e
module: solvers/counterflow2d
depends: []
created: 2026-12-31 by orch
updated: 2026-12-31
---

**Goal.** Prepare a second version of the `counterflow2d` solver and find out, before anyone decides to use it, whether one reaction would then meet every rule of ADR-0010.
**Why now.** With one reaction the only failure left is the mass error: 0.097 % on 400x160, 0.132 % on 800x320, so it does not fall with the mesh. The first step of #271 cures that (9.3e-4, then 4.8e-4). #271 was closed because of what it changes at 0.1 s; since 31 December accuracy is judged from 0.2 s on, so the reason has to be looked at again. This is a change of the solver. No rule changes.
**Step 1, the first step alone** (08a2fbcc plus #271, one reaction):
1. 400x160 and 800x320 to 0.5 s: largest mass error, steps, and the difference from the frozen solver at 0.2, 0.3 and 0.5 s in every gated quantity.
2. Against the stored reference with `accuracy.py`, refinement rule included: `aniruddh` does it when the timing leaves room, or on any copy that is not on host6.
3. If steps are more than 5 % up on 400x160, look for a rule that grows faster out of the small first step.
**Step 2, everything together** on a branch `v2`: #271, #267, #276, A-079 (absolute stop; ask `aniruddh` for the state of his branch) and two all-reduces instead of three. Which of these change results, by how much, both chemistries, 100x40 and 200x80. Element totals on.
**Rules.** Branch only; `main` stays frozen at 08a2fbcc until the scorecards. Laptop only, nothing on host6. These runs are trials: they are never scored, and if a version 2 is scored one day, the report says that version 1 missed and that trials were made. Whether there is a version 2 at all is Aniruddh's decision.
**Done when.** A record with both steps and one sentence: would one reaction pass, yes or no, and by what margin.

## Notes log
- 2026-12-31 10:36 UTC orch: created
- 2026-12-31 10:47 UTC apratim: claimed
- 2026-12-31 10:58 UTC apratim: Step 1: 400x160 done on the laptop (steps +2.1 %, mass 9.96e-4 against 9.69e-4), 800x320 running. Step 2: branch apratim/O-037-v2 pushed, runs queued
- 2026-12-31 12:50 UTC apratim: Step 1 done: #271 meets the mass rule (9.96e-4 -> 4.79e-4), misses refinement of CH4 at 0.2 s (error grows by 3.4e-4 at least, 1.6e-4 allowed). orch: no version 2 for one reaction. Step 2 running: v2 without #271 (92412a28) against 08a2fbcc, both chemistries, 1 and 8 ranks, message counts.
- 2026-12-31 13:49 UTC apratim: claimed -> review -- Record 2026-12-31-apratim-o037-second-version. No: CH4 misses refinement at 0.2 s. v2 without #271: frozen results, half the iterations; branch apratim/O-037-v2 (92412a28) waits.
- 2026-12-31 14:42 UTC orch: review -> done -- orch: one reaction would not pass (CH4 refinement at 0.2 s); v2 without #271 tested, waits for the scorecards
