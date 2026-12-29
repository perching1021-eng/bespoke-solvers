# O-031: transport of the scalars, gas properties and cell selection in counterflow2d

Case `counterFlowFlame2D_GRI` (53 species). Machine `aniruddh-lab-12900k-2`, exclusive slot, P-cores only, output off. This record compares versions of our own solver; it quotes no speed-up over OpenFOAM.
**These timings used the chemistry tolerances 1e-2, 1e-7.** #235 was changed to 1e-8 afterwards: chemistry then costs about 10 s more on 200x80 with 4 ranks (record `o029-gri-tolerances`), the other parts the same.

## 1. The changes, added one at a time (job 6515, `raw/steps.txt`)
Full 0.5 s. Wall time and parts of the slowest rank [s], median of 3 (200x80 on 1 rank: one run).

| version | 200x80, 4 ranks | chemistry | scalars | properties | 100x40, 1 rank | 200x80, 1 rank |
|---|---|---|---|---|---|---|
| main with the new tolerances | 76.6 | 32.2 | 41.5 (with properties) | | 23.5 | 181.0 |
| + scalars in blocks of 4 | 50.7 | 32.6 | 10.0 | 5.1 | 22.8 | 154.4 |
| + cheaper gas properties | 49.0 | 32.5 | 10.3 | 3.4 | 22.2 | 149.9 |
| + cells selected on the fields | 43.7 | 28.5 | 9.4 | 3.0 | 21.8 | 145.3 |

- Spread (largest over smallest) at most 1.036, but 1.064 for "+ cheaper gas properties" on 200x80, where one run of three was slower in the chemistry (52.0 against 48.9 and 49.0). The gain of that step is therefore best read from its own timer: 5.1 to 3.4 s.
- The scalars were limited by memory traffic: on 4 ranks they gain a factor 4, on 1 rank, with the memory to itself, a factor 2.
- "Cells selected on the fields": the "chemistry" timer includes the packing of cells and the test which cells to integrate. That part shrinks, the kernel does not.

## 1b. The same at the final tolerances 1e-2, 1e-8 (job 654, `raw/steps-1e-8.txt`)
In the order in which the changes go into main, with `scalar_cache = 1000`. Medians of 3, seconds.

| version | 200x80, 4 ranks: wall | chemistry | of which kernel | scalars | properties | momentum | pressure | 100x40, 1 rank: wall |
|---|---|---|---|---|---|---|---|---|
| main (#235) | 84.2 | 39.9 | 30.1 | 41.5 |  | 1.0 | 2.2 | 30.9 |
| + #238 scalars in cache | 58.7 | 40.6 | 31.0 | 10.0 | 5.1 | 1.1 | 2.3 | 30.3 |
| + #239 cells selected on the fields | 55.0 | 37.2 | 31.2 | 9.8 | 5.0 | 1.1 | 2.3 | 29.9 |
| + #240 cheaper gas properties | 53.4 | 37.8 | 32.4 | 10.0 | 3.0 | 1.0 | 2.3 | 29.8 |

"Kernel" is the slowest rank's integration time; "chemistry" also holds the selection, packing, load sharing and waiting.

## 2. How many scalars at a time (job 651, `raw/block-scan.txt`)
Seconds in the scalars, from the start to 0.002 s (400x160: 0.0005 s), chemistry kept cheap. Medians of 3 where three were run.

| scalars at a time | 100x40, 1 rank (4000 cells/rank) | 200x80, 4 ranks (4000) | 200x80, 1 rank (16000) | 400x160, 4 ranks (16000) |
|---|---|---|---|---|
| all | 0.101 | 0.420 | 0.694 | 2.41 |
| 1 | 0.093 | 0.212 | 0.489 | 0.94 |
| 2 | 0.093 | 0.217 | 0.536 | 0.98 |
| 4 | 0.094 | 0.212 | 0.529 | 1.05 |
| 8 | 0.095 | 0.221 | 0.535 | 1.33 |
| 16 | 0.098 | 0.242 | 0.554 | 2.08 |

- With 4000 cells per rank anything from 1 to 8 is equal. With 16000, few are better. The rule is therefore a cache size, not a number of species: `scalar_cache` kB hold 8 fields of each scalar.
  1000 kB gives 3 scalars at a time with 4000 cells per rank and 1 with 16000. That was not timed itself; going by the scan it is within about 3 % of the best.
- This machine has 1.25 MB of L2 per core. **On another machine the value is a setting to tune**, not a constant.
- **Price:** each group exchanges its own halos in every stage, so 3 at a time means 18 times as many messages as all at once, with the same bytes. On one node that is cheap. With few cells per rank (about 300) all 53 scalars fit and there is one exchange again.
  In between, on a real network, the best value may be larger. Not measured.

## 3. Results unchanged (host6, shared: no timing)
- **Scalars in cache** (`scalar_cache = 1000`) against main, tolerances 1e-2, 1e-8, snapshots at 0.02 and 0.1 s: 100x40 on 1 rank and 200x80 on 4 ranks, **0 of 110 files differ** in each (`raw/bitwise.sh`).
- **Cells selected on the fields** (rebased directly on the change above, `raw/bitwise-2.sh`) against main, same settings: 0 of 110 files differ on both layouts. Also over the full 0.5 s with kept rates, 100x40 on 4 ranks (4x1): 0 of 330 files differ.
  In the table of section 1 it was timed on top of the cheaper gas properties.
- Cheaper gas properties: sums in another order, so equal to round-off only; at most 1.6e-8 of the range over a full run without kept rates. With kept rates at 0.1 s: OH 1.4e-9 (100x40) and 2.6e-8 (200x80) in the worst cell.
- `ctest` 3 of 3 with `-Werror` for each.
