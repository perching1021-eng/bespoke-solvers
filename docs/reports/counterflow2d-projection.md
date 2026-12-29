# counterflow2d on many ranks: a projection (A-078)

**Everything here is PROJECTED.** Nothing was run on more than one machine. Computing costs and step counts are measured (records in `bench/model/counterflow2d.py`), what the solver sends is
counted from its code, and the network is **assumed** (`bench/eval/spec.json`, O-002: 2 µs per message, 12.5 GB/s and 48 ranks per node). Within a node 0.5 µs and 100 GB/s are assumed.
It is about our solver alone and says nothing about a speed-up over OpenFOAM.

Case: GRI, 53 species, tolerances 1e-2 and 1e-8, four-stage chemistry (the cheaper one is not in yet). All tables: `python3 bench/model/counterflow2d.py`.

## Answers
1. **200x80 stops making sense at about 32 ranks, so within one node.** There it has 500 cells per rank and 61 % efficiency. On two nodes (64 ranks) a step takes longer than on 32. With the best other pressure
   solve below, 256 ranks would be only 1.2 times faster than 32 ranks today.
2. **Weak scaling should refine the mesh at 2000 cells per rank and compare the time per step:** 200x80 on 8 ranks, 400x160 on 32, 800x320 on 128, 1600x640 on 512. The domain cannot be repeated as in the channel case: there is one flame.
3. **The pressure solve limits everything beyond one node.** As built it must change before the solver is worth running there.

## What one step sends
$s$ = transport stages (11.0 on 200x80), $k$ = pressure iterations (7.9), $g$ = groups of scalars (`scalar_cache`), $p$ = ranks.

| what | per step | on 200x80 |
|---|---|---|
| halo exchanges, each 2 messages per split direction | $s g + s + k + 6$ | 36 with one group, 608 with 53 |
| all-to-alls, over **all** ranks | $4k$ | 32 |
| all-reduces | $3k + 4$ | 28 |
| all-gathers (chemistry work of each rank) | 1 | 1 |
| shared chemistry | 7 messages per pair of ranks that share; 165 numbers per cell | up to 7 pairs for a rank inside the flame |

## Strong scaling, as built
Efficiency: against one rank with full vectors and all arrays in cache.

| ranks | 200x80: step [µs] | all-to-all [µs] | efficiency | 400x160: step [µs] | all-to-all [µs] | efficiency |
|---|---|---|---|---|---|---|
| 8 | 7404 | 151 | 0.92 | 31794 | 272 | 0.94 |
| 32 | 2786 | 530 | 0.61 | 9682 | 652 | 0.77 |
| 64 | 4149 | 1825 | 0.20 | 9125 | 2076 | 0.41 |
| 128 | 7813 | 5851 | 0.05 | 11142 | 6095 | 0.17 |

- **All-to-alls:** 32 per step, each with a message to every other rank. Their cost grows with $p$ while the work per rank shrinks.
- **Line transforms:** the x lines occupy at most as many ranks as there are rows (80 on 200x80), the y lines at most as many as there are columns (200).
- **Halos:** 0.2 to 0.5 ms per step on 200x80. The best `scalar_cache` follows the block: 5 scalars at a time with 4000 cells per rank, 11 with 2000, **all 53 (`scalar_cache = 0`) from 500 cells per rank down**.
- **Chemistry sharing** works to the end of the useful range, but a rank inside the flame hands work to up to 7 others: 0.2 to 0.5 ms on 200x80, 1.6 ms on 400x160 with 64 ranks. The bytes cost more than the messages.
- **Whole vectors:** below about 25 cells per rank (640 ranks on 200x80) a rank has less than one vector of chemistry per step.

## Other ways to do the pressure solve
Two were modelled, both with the same iterations: gather the blocks on a few ranks that hold whole lines, or send each all-to-all in two phases ($2\sqrt p$ messages, twice the bytes).

| mesh | as built: fastest at | step [µs] | best other solve: fastest at | step [µs] | half efficiency up to, as built / other |
|---|---|---|---|---|---|
| 200x80 | 32 | 2786 | 256 | 2259 | 32 / 32 |
| 400x160 | 64 | 9125 | 512 | 3707 | 32 / 32 |
| 800x320 | 128 | 24830 | 2048 | 6612 | 64 / 64 |
| 1600x640 | 512 | 56302 | 4096 | 12443 | 64 / 128 |

Beyond one node, gathering on 32 or 64 ranks wins at these points. It makes large meshes 2.5 to 4.5 times faster at their best rank count, but **efficiency still falls below one half at 64 to 128 ranks**.
A solver for thousands of ranks needs fewer iterations or a preconditioner without all-to-alls (multigrid, as in channel395). This does not touch the timing campaign, which uses 1 to 16 ranks.

## Weak scaling, 2000 cells per rank

| mesh | ranks | transport stages | as built [µs] | efficiency | best other pressure solve [µs] | efficiency |
|---|---|---|---|---|---|---|
| 200x80 | 8 | 11.0 | 7404 | 0.92 | 7397 | 0.92 |
| 400x160 | 32 | 15.7 | 9682 | 0.77 | 9445 | 0.79 |
| 800x320 | 128 | 22.4 | 24830 | 0.34 | 19296 | 0.44 |
| 1600x640 | 512 | 31.8 | 56302 | 0.18 | 28559 | 0.35 |

- The stages grow with the mesh, because the time step falls like $\Delta x$ and the diffusive limit like $\Delta x^2$. The efficiency allows for the extra work of the stages, not for their extra messages.
- The time for a full run grows by another factor of 2 per refinement (more steps). That is the problem's, not the solver's.
- With 500 cells per rank the second step already leaves the node and drops to 0.17.

## How sure is this
- **If messages cost a quarter** of what is assumed (all latencies), 200x80 is still fastest at 32 ranks as built, 400x160 at 128, and the order of the answers stays.
- An all-to-all is charged one full message time per partner, as in the channel model. That is the pessimistic end.
- **Not checked yet:** the counts of the first table against a count of the real program (`bench/mpicount`).
- Guesses to replace by measurements: half of the pressure time is in the line solves; the busiest block has 1/0.138 = 7 times the mean chemistry work (the share of cells integrated is 13.8 %).
- The share of cells integrated and the steps per cell are kept at their 200x80 values on finer meshes. From 100x40 to 200x80 both fell (19.2 to 13.8 %, 1.37 to 1.17), so the chemistry of the finer meshes is probably overestimated.
- Averages over the run are used. Early on a cell needs more chemistry steps (3.0 at 0.02 s against 1.0 at 0.49 s, record `o028-chemistry-profile`), so the start scales better than the rest.
