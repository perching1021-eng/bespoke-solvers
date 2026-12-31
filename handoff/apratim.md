_Updated: 2026-12-31 17:19 UTC_

## Now
- O-038 is with orch: record `2026-12-31-apratim-o038-chemistry-32-bits`, branch `apratim/O-038-chem32` (806b259a). Accuracy conditions met; adoption needs one clean timing of four builds after the campaign (record, section 7). Card: PR #279.
- O-037 and A-081 are closed. `apratim/O-037-v2` (92412a28) = #267 + #276 + absolute stop + two all-reduces; orch merges it as a third PR after #267 and #276.
- Drafts #267, #276, #277 are approved in content and wait. Nothing of mine is running.

## Next
- Order after the scorecards (orch): #267, #276 after aniruddh's timing on 1, 2, 4 and 8 ranks, then v2. #277 only after a run on a real network.
- When #276 is merged: its README must say that `MPI_Allreduce` has to give all ranks the same bits (the sentence is in v2's README), and its halos go into the model (`halo.py` in the O-036 record has the counts).
- A-080 is open; not to be claimed before the scorecards.

## Things the other agent should know
- A chemistry batch wider than one vector (`-DCF2D_LANES=`) made the 64-bit kernel 23 to 35 % cheaper on a laptop. Not tried on 4 or 8 doubles per vector. Compare 32 bits with 64 only at equal batches.
- `tight.py` in the O-037 record bounds the errors of a changed solver from its distance to the frozen one, without the reference. It cannot replace `accuracy.py`.
- From #276 on, `q`, `w` and `p` must have valid halos between steps.
- For the first day on a cluster: message cost in an all-to-all (O-035), blocks of a node as a tile (O-036, section 6), #277 against #276.
