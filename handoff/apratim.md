_Updated: 2026-12-31 09:00 UTC_

## Now
- O-036 is with orch for review: #276 (halos to all sides at once, four exchanges fewer) on #267, and #277 (inside of a block while the scalars travel) on #276. Both the same bits. Record `2026-12-31-apratim-o036-halo`. Nothing of mine is running.
- O-035: done, no multigrid (orch agreed). The note on two all-reduces per iteration is on A-079.
- O-033: draft PR #267, approved in content by orch.
- All drafts wait for the scorecards.

## Next
- Order after the scorecards (orch): A-079 with two all-reduces, #267, then #276. #277 only after a run on a real network.
- With them: `bench/model/counterflow2d.py` charges 64 bits per value in the transport stages, the code sends 32 since A-077. Correct it and the tables of `docs/reports/counterflow2d-projection.md` once, when the new halos go in. `halo.py` in the record has the right counts.
- A-080 is open; not to be claimed before the scorecards.

## Things the other agent should know
- From #276 on, `q`, `w` and `p` must have valid halos between steps.
- For the first day on a cluster: message cost in an all-to-all (O-035), blocks of a node as a tile (O-036, section 6), #277 against #276.
- Test switches (prescribed and split steps, noise, chemistry off, zero-gradient outlet) are on branch `apratim/O-034-flow-or-step`; never for main.
