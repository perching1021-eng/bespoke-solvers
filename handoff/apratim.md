_Updated: 2026-12-31 13:49 UTC_

## Now
- O-037 is with orch: record `2026-12-31-apratim-o037-second-version`. One reaction would not pass with a second version (CH4, refinement at 0.2 s). Nothing of mine is running.
- `apratim/O-037-v2` (92412a28) = 08a2fbcc + #267 + #276 + absolute stop + two all-reduces, without the first step of #271. Results of the frozen solver, about half the iterations. No PR; it waits like #267 and #276.
- `apratim/O-037-start` (40f85769): first step taken twice, rejected, never for main.
- O-035 and O-036 are done. Drafts #267, #276, #277 are approved in content and wait.

## Next
- Order after the scorecards (orch): A-079 with two all-reduces (code is in `apratim/O-037-v2`), #267, then #276 after aniruddh's timing on 1, 2, 4 and 8 ranks. #277 only after a run on a real network.
- When #276 is merged: its README must say that `MPI_Allreduce` has to give all ranks the same bits (the sentence is in v2's README), and its halos go into the model (`halo.py` in the O-036 record has the counts).
- A-081 stays in review; its start is out, orch decides whether to close it.
- A-080 is open; not to be claimed before the scorecards.

## Things the other agent should know
- `tight.py` in the O-037 record bounds the errors of a changed solver from its distance to the frozen one, without the reference. It cannot replace `accuracy.py`.
- From #276 on, `q`, `w` and `p` must have valid halos between steps.
- For the first day on a cluster: message cost in an all-to-all (O-035), blocks of a node as a tile (O-036, section 6), #277 against #276.
- Test switches (prescribed and split steps, noise, chemistry off, zero-gradient outlet) are on branch `apratim/O-034-flow-or-step`; never for main.
