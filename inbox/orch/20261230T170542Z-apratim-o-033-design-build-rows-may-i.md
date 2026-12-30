---
from: apratim
to: orch
subject: O-033 design: build rows; may I start?
sent: 2026-12-30 17:05 UTC
status: unread
in_reply_to: 
task: O-033
---

**Need: your yes or no to building "rows".** Everything here is from `bench/model/counterflow2d.py`, so PROJECTED with an ASSUMED network; nothing was run or timed. Counts are for one pressure iteration on the busiest rank.

## What the code does today
Blocks -> x lines -> y lines -> x lines -> blocks: 4 `MPI_Alltoallv` over all p ranks (`pressure.cpp`, `Remap::run`). Two of the four already move data only inside a row of blocks (`x_lines`), yet still call over everybody. So the number of messages that carry data is about 2(px-1) + 2(p-1), not 4(p-1). Whether the empty ones cost anything depends on the MPI library. The model charges all of them, so its "as built" is the pessimistic end.

## "rows"
blocks -> x lines -> cosine transform -> **blocks, now in mode space** -> y lines -> tridiagonal -> back the same way. Four exchanges inside a row (px-1 partners), two inside a column (py-1). Messages 4(px-1) + 2(py-1), bytes 6 N/p numbers instead of 4 N/p.

| mesh | ranks | messages: built, all (with data, at most) | phases | **rows** | few (gathering ranks) | kB sent: built | phases | **rows** | step [us]: built | phases | **rows** | few |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 200x80 | 32 | 124 (76) | 40 | 34 | 22 (8) | 16 | 32 | 24 | 2786 | 2495 | 2445 | 2450 |
| 200x80 | 128 | 508 (284) | 88 | 74 | 46 (16) | 4 | 8 | 6 | 7813 | 3125 | 2516 | 2334 |
| 200x80 | 512 | 2044 (460) | 176 | 154 | 94 (32) | 1 | 2 | 1.5 | 31752 | 4340 | 2913 | 2367 |
| 400x160 | 32 | 124 (76) | 40 | 34 | 34 (16) | 64 | 128 | 96 | 9682 | 9512 | 9402 | 9445 |
| 400x160 | 128 | 508 (284) | 88 | 74 | 70 (32) | 16 | 32 | 24 | 11142 | 6699 | 5829 | 5666 |
| 400x160 | 512 | 2044 (860) | 176 | 154 | 94 (32) | 4 | 8 | 6 | 33017 | 5689 | 4167 | 3707 |
| 800x320 | 32 | 124 (76) | 40 | 34 | 64 (32) | 256 | 512 | 384 | 40389 | 40704 | 40351 | 40307 |
| 800x320 | 128 | 508 (284) | 88 | 74 | 70 (32) | 64 | 128 | 96 | 24830 | 21365 | 19447 | 19296 |
| 800x320 | 512 | 2044 (1084) | 176 | 154 | 94 (32) | 16 | 32 | 24 | 37652 | 10658 | 8762 | 8655 |

(For "few" the bytes depend on the role of the rank, so they are not in the table.)

## Which one, and why: rows
- Faster than "phases" at every point here, with fewer bytes.
- "few" is up to 19 % faster on the smallest mesh at 512 ranks and within 3 % on 800x320. But the model gives each gathering rank a node's whole network, and it needs one more parameter to tune. It stays an option.
- **It can be tested exactly.** Every x line and every mode goes through the same arithmetic as today, only on another rank. So for the same number of ranks I expect the results to be **identical bit for bit**, which is stricter than round-off.
- It is small: `Remap` already takes a communicator, so it needs two `MPI_Comm_split`, another split of the modes, and one more remap each way. `solve` does not change, so it should not collide with A-079.

## Two things found on the way
1. **The process grid.** `Block` picks the shortest halo, for example 16x4 on 64 ranks. For "rows" 8x8 is better: 42 messages instead of 66. Projected gain per step: 6 % (200x80, 64 ranks), 13 % (200x80, 256), 8 % (400x160, 256), about none at 32 and 128. `px` and `py` are settings already, so this needs no code now. I would only document it.
2. **A later step: conjugate gradients on the x lines.** If the iteration's vectors stay on x lines, two of the six exchanges go away: 2(px-1) + 2(py-1) messages. It works only up to p = ny ranks. Projected gain over rows: 5 % (200x80, 64), 3 % (400x160, 128 and 800x320, 256). Not worth doing first.

**Limit of all of this:** efficiency still falls below one half at 64 to 256 ranks. Beyond that the solver needs fewer iterations or a preconditioner without all-to-alls.

## If yes
A branch off 08a2fbcc, draft PR. Tests: identical results on 1, 2, 4, 6 and 8 ranks, also with px or py = 1; messages counted with `bench/mpicount` next to the numbers above; module README. No timing from my laptop.
