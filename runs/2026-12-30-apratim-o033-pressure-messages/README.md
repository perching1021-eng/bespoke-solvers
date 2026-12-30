# O-033: messages of the pressure solve, before and after the row and column exchanges

- **Codes:** old = 08a2fbcc (frozen), new = 98d87707 (branch `apratim/O-033-pressure-rows`).
- **Machine:** a laptop (Apple M1, 8 cores), Open MPI 5.0.11. Counts only; no timing was taken and none should be read from this.
- **Method:** `raw/driver.cpp` does 40 pressure solves of a rough problem (density ratio up to 7, tolerance 1e-9, 26 iterations each) and writes the raw bits of the solutions.
  Messages come from Open MPI's own monitor (`pml_monitoring`), which sits below the collectives. A second run does only the halo exchanges and reductions; the difference is the all-to-alls. Messages to oneself are left out.

## Results
Mean per rank and iteration, 100x40 (all 28 cases, two meshes: `raw/counts.txt`):

| ranks | grid | messages old | messages new | bytes old | bytes new |
|---|---|---|---|---|---|
| 4 | 2 x 2 | 8 | 6 | 20000 | 24000 |
| 6 | 3 x 2 | 14 | 10 | 15995 | 19552 |
| 8 | 8 x 1 | 28 | 28 | 14000 | 14000 |
| 8 | 4 x 2 | 20 | 14 | 13000 | 16000 |
| 8 | 2 x 4 | 16 | 10 | 11000 | 14000 |
| 8 | 1 x 8 | 14 | 14 | 7000 | 7000 |

1. **Counted = formula in all 28 cases:** old 2(px-1) + 2(p-1), new 4(px-1) + 2(py-1).
2. **Empty messages are not sent** by this Open MPI, with either of its algorithms (linear, pairwise). The monitor does count messages of zero bytes (tested). Other MPI libraries were not tested.
3. So `bench/model/counterflow2d.py`, which takes 4(p-1) for the code as built, counts too many: 28 instead of 20 on 4 x 2, 252 instead of 156 on 16 x 4. "rows" is right.
4. **Same bits** in all 28 cases (1, 2, 4, 6, 8 ranks, every grid, 100x40 and 37x26). The test can see a difference: 1 rank against 4 x 2 differs in about 90 % of the values, by at most 1e-20.
5. Full solver, one reaction, the same 28 cases, to 5 ms (100x40) and 20 ms (37x26): all output files are the same (12 digits), and so are all step lines.
6. Full solver, GRI (53 species, `config/gri.ini`), 100x40: all 56 output files (12 digits) and all step lines are the same, to 5 ms on 1x1, 2x2, 3x2, 4x2, 8x1 and 1x8 ranks, and to 0.1 s on 4x2.
7. **GRI bit for bit:** both codes built with 17 digits in the output instead of 12 (enough to tell any two doubles apart; nothing else changed). 100x40 to 0.1 s, through ignition, 292 steps, on 2x2, 3x2 and 4x2 ranks: all 56 files and all step lines are the same.
   Control: 4x2 against 2x2 with the new code differs in 4000 of 4000 temperatures over the snapshot's cells, so the comparison can see a last digit.
