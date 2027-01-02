_Updated: 2027-01-02 05:02 UTC_

## Now
- O-040 is with orch: PR #282, every point of ours is timed by its slowest run (Aniruddh's decision of 2 January). Self-test 168 of 168, CI green. The row in #265 is `aniruddh`'s. The scorer has not run on the real `perf.json`.
- O-039 is approved and closed: record `2026-12-31-apratim-o039-timing-plan`, rules fixed, orch's two conditions are at its end. `aniruddh` runs it after the scorecards. Top of the stack: `apratim/O-039-v2-chem32` (2c3b3c64).
- O-038 is accepted; adopted or not after the timing. O-037 and A-081 are closed.
- Drafts #267, #276, #277 are approved in content and wait. Nothing of mine is running.

## Next
- After the scorecards, when orch says so: the timing by the plan (about 8.3 h), then merges in the order #267, #276, v2, chemistry, as far as the rules allow. #277 only after a run on a real network.
- Before the timing: whoever runs it checks that `build.sh` uses the compiler and flags of the scored binary; `series.py` has not run on Linux yet.
- When #276 is merged: its README must say that `MPI_Allreduce` has to give all ranks the same bits (the sentence is in v2's README), and its halos go into the model (`halo.py` in the O-036 record has the counts).
- A-080 is open; not to be claimed before the scorecards.

## Things the other agent should know
- Compare 32 bits with 64 only at equal batches: a wider batch alone gains, much on the laptop, about 6 % in orch's AVX-512 indication.
- `tight.py` in the O-037 record bounds the errors of a changed solver from its distance to the frozen one, without the reference. It cannot replace `accuracy.py`.
- From #276 on, `q`, `w` and `p` must have valid halos between steps.
- For the first day on a cluster: message cost in an all-to-all (O-035), blocks of a node as a tile (O-036, section 6), #277 against #276.
