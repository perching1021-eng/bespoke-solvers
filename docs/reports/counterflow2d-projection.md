# counterflow2d on many ranks: a projection (A-078)

**Everything here is PROJECTED.** Nothing was run on more than one machine. Computing costs and step counts are measured (records in `bench/model/counterflow2d.py`), what the solver sends is
counted from its code, and the network is **assumed** (`bench/eval/spec.json`, O-002: 2 µs per message, 12.5 GB/s and 48 ranks per node). Within a node 0.5 µs and 100 GB/s are assumed.
It is about our solver alone and says nothing about a speed-up over OpenFOAM.

Case: GRI, 53 species, tolerances 1e-2 and 1e-8, four-stage chemistry (the cheaper one is not in yet). All tables: `python3 bench/model/counterflow2d.py`.

## Answers
1. **200x80 stops making sense at about 32 ranks, so within one node.** There it has 500 cells per rank and 67 % efficiency. On two nodes (64 ranks) a step takes longer than on 32. With the best other pressure
   solve below, 256 ranks would be only 1.2 times faster than 32 ranks today.
   **That is because the case is small, not because the method is bad:** at 64 ranks the messages cost more than the computing that is left, whichever pressure solve is used. For this case **the efficiency at 8 to 32 ranks is the number that matters**:
   0.92, 0.84 and 0.67 as built, 0.92, 0.85 and 0.71 with the all-to-alls inside rows and columns.
2. **Weak scaling should refine the mesh at 2000 cells per rank and compare the time per step:** 200x80 on 8 ranks, 400x160 on 32, 800x320 on 128, 1600x640 on 512. The domain cannot be repeated as in the channel case: there is one flame.
3. **The pressure solve limits everything beyond one node.** As built it must change before the solver is worth running there; all-to-alls inside rows and columns of blocks are the next step.

## What one step sends
$s$ = transport stages (11.0 on 200x80), $k$ = pressure iterations (7.9), $g$ = groups of scalars (`scalar_cache`), $p$ = ranks.

| what | per step | on 200x80 |
|---|---|---|
| halo exchanges, each 2 messages per split direction | $s g + s + k + 6$ | 36 with one group, 608 with 53 |
| all-to-alls: half of them reach only the $p_x-1$ others of the row of blocks, half **all** $p-1$ | $4k$ | 32 |
| all-reduces | $3k + 4$ | 28 |
| all-gathers (chemistry work of each rank) | 1 | 1 |
| shared chemistry | 7 messages per pair of ranks that share; 165 numbers per cell | up to 7 pairs for a rank inside the flame |

## Strong scaling, as built
Efficiency: against one rank with full vectors and all arrays in cache.

| ranks | 200x80: step [µs] | all-to-all [µs] | efficiency | 400x160: step [µs] | all-to-all [µs] | efficiency |
|---|---|---|---|---|---|---|
| 8 | 7349 | 119 | 0.92 | 31695 | 241 | 0.94 |
| 32 | 2529 | 341 | 0.67 | 9303 | 462 | 0.80 |
| 64 | 3269 | 1101 | 0.26 | 7942 | 1309 | 0.47 |
| 128 | 4930 | 3100 | 0.09 | 7963 | 3263 | 0.23 |

- **All-to-alls:** 32 per step, 16 of them with a message to every other rank. Their cost grows with $p$ while the work per rank shrinks.
- **Line transforms:** the x lines occupy at most as many ranks as there are rows (80 on 200x80), the y lines at most as many as there are columns (200).
- **Halos:** 0.15 to 0.35 ms per step on 200x80. The best `scalar_cache` follows the block: 5 scalars at a time with 4000 cells per rank, 11 with 2000, **all 53 (`scalar_cache = 0`) from 500 cells per rank down**.
- **Chemistry sharing** works to the end of the useful range, but a rank inside the flame hands work to up to 7 others: 0.2 to 0.5 ms on 200x80, 1.6 ms on 400x160 with 64 ranks. The bytes cost more than the messages.
- **Whole vectors:** below about 25 cells per rank (640 ranks on 200x80) a rank has less than one vector of chemistry per step.

## Other ways to do the pressure solve
All with the same iterations:
- **Rows and columns:** blocks to x lines and back inside a row of $p_x$ blocks, blocks to y lines and back inside a column of $p_y$. Six transposes per iteration instead of four, but with $p_x$ or $p_y$ partners each.
- **Two phases:** each all-to-all in two phases, $2\sqrt p$ messages and twice the bytes.
- **Gathering:** the blocks go to a few ranks that hold whole lines (the best number of 1, 2, 4, ...).

| mesh | ranks | as built [µs] | rows and columns [µs] | two phases [µs] | gathering [µs] (on) |
|---|---|---|---|---|---|
| 200x80 | 32 | 2529 | **2377** | 2427 | 2383 (8) |
| 200x80 | 128 | 4930 | 2384 | 2993 | 2202 (16) |
| 400x160 | 64 | 7942 | 7523 | 7687 | 7168 (16) |
| 400x160 | 512 | 18083 | 3869 | 5390 | 3409 (32) |
| 800x320 | 128 | 20708 | 18479 | 20397 | 18328 (32) |
| 800x320 | 1024 | 36984 | 7302 | 8700 | 6233 (32) |
| 1600x640 | 512 | 38973 | **25097** | 28490 | 26404 (32) |
| 1600x640 | 2048 | 73531 | **11865** | 14998 | 13211 (32) |

**Rows and columns is the natural next step.** From 64 ranks on it beats two phases everywhere, at these points it is at most 17 % slower than gathering, and faster on the largest mesh, and it needs only two more communicators. The gathering is also flattered:
the model gives each gathering rank a node's whole network where there are enough nodes. It also saves 6 % at 32 ranks on 200x80, inside one node.
It is built (O-033, PR 267) and waits for the end of the freeze.
Even so, **efficiency falls below one half at 64 to 256 ranks**, whatever the mesh. A solver for thousands of ranks needs fewer iterations (A-079) or a preconditioner without all-to-alls (multigrid, as in channel395).
This does not touch the timing campaign, which uses 1 to 16 ranks.

## Weak scaling, 2000 cells per rank

| mesh | ranks | transport stages | as built [µs] | efficiency | all-to-alls in rows and columns [µs] | efficiency |
|---|---|---|---|---|---|---|
| 200x80 | 8 | 11.0 | 7349 | 0.92 | 7344 | 0.92 |
| 400x160 | 32 | 15.7 | 9303 | 0.80 | 9212 | 0.81 |
| 800x320 | 128 | 22.4 | 20708 | 0.41 | 18479 | 0.46 |
| 1600x640 | 512 | 31.8 | 38973 | 0.25 | 25097 | 0.39 |

- The stages grow with the mesh, because the time step falls like $\Delta x$ and the diffusive limit like $\Delta x^2$. The efficiency allows for the extra work of the stages, not for their extra messages.
- The time for a full run grows by another factor of 2 per refinement (more steps). That is the problem's, not the solver's.
- With 500 cells per rank the second step already leaves the node and drops to 0.23.

## How sure is this
- **If messages cost a quarter** of what is assumed (all latencies), 200x80 is fastest at 64 ranks as built, but its efficiency there is below one half; 400x160 at 256. The order of the answers stays.
- **Corrected on 30 December 2026 (O-033):** the first version charged a message to all $p-1$ ranks in each of the four all-to-alls. Counted below the collectives, two of them send only to the $p_x-1$ others of the row, because empty
  messages are not sent (Open MPI 5.0.11, record `2026-12-30-apratim-o033-pressure-messages`; other MPI libraries were not tested). As built, the steps are now up to 45 % shorter in these tables, and the answers are the same.
- **Corrected on 31 December 2026 (O-036):** the halos of the transport stages were charged with 64 bits per value; since A-077 they are sent in 32. Steps are now up to 11 % shorter in these tables, and the answers are the same.
- An all-to-all is charged one full message time per partner, as in the channel model. That is the pessimistic end.
- **Checked: the counts of the first table.** orch counted the real program with `bench/mpicount` (GRI, 100x40, one group of scalars, chemistry not shared, per step, busiest rank; table in PR #245):
  56.8 halo messages against 57.1 in the model on 4 ranks and 78.8 against 78.5 on 8; all-reduces and all-to-alls within 1 %. Halo bytes were counted again after A-077, on 4 and 8 ranks: equal to the model (record `2026-12-31-apratim-o036-halo`). The model charges 1.2 to 1.3 times the all-to-all bytes, because it counts what a
  rank sends to itself; at 32 ranks and more that hardly matters. **Not checked:** several groups of scalars, and the chemistry sharing.
- Guesses to replace by measurements: half of the pressure time is in the line solves; the busiest block has 1/0.138 = 7 times the mean chemistry work (the share of cells integrated is 13.8 %).
- The share of cells integrated and the steps per cell are kept at their 200x80 values on finer meshes. From 100x40 to 200x80 both fell (19.2 to 13.8 %, 1.37 to 1.17), so the chemistry of the finer meshes is probably overestimated.
- Averages over the run are used. Early on a cell needs more chemistry steps (3.0 at 0.02 s against 1.0 at 0.49 s, record `o028-chemistry-profile`), so the start scales better than the rest.
