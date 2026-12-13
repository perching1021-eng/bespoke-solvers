# A-028 checks (lab-2, aniruddh-lab-12900k-2): build, ctest, bitwise identity, auto picks

**Builds.**
- B: branch `aniruddh/A-028-mg-grid-chooser` at 12c9ec5, built with `-DCH395_WARNINGS_AS_ERRORS=ON`.
- A: main 4e7dab2.
- Both are Release builds on lab-2. The job script is `343-X-a028-m2.sh`; `job-343.log` is its log.

**ctest (B):** 12 of 12 pass. `test_procgrid` includes the A-028 picks and the target-mesh table (strong 7680x76x11520 at 900–1.38 M
ranks, weak meshes at 1024–1.17 M ranks: span ≤ 1.10 and long $x$ rows).

**Bitwise identity** (orch's requirement: the grid choice changes only the grid).
- Setup: 100 steps from the scorecard restart, 60x76x90, np 4, mg mixed, 2 fixed V(2,1), CFL 1.
- `restart.bin` compared with `cmp`:
  - A vs B on fixed 2x1x2: IDENTICAL;
  - A vs B on fixed 4x1x1: IDENTICAL;
  - B with `run.dims auto` (it picks 2x1x2) vs B fixed 2x1x2: IDENTICAL.

**Auto picks** (B, 3 steps each). The one-node network is `run.grid_beta_s_per_byte` = default / 20.

| mesh | np | target network | one node | measured faster (lab-4 grid pairs) |
|---|---|---|---|---|
| stock 60x76x90 | 2 | 1x1x2 | 2x1x1 | 2x1x1 by 1.0 % |
| stock | 4 | 2x1x2 | 2x1x2 | 2x1x2 by 3 % (vs 4x1x1) |
| stock | 5 | 1x1x5 | 1x1x5 | (not measured) |
| x4 120x76x180 | 2 | 1x1x2 | 1x1x2 | 2x1x1 by 1.7 % |
| x4 | 4 | 2x1x2 | 2x1x2 | 2x1x2 by 10 % (vs 4x1x1) and 17 % (vs 1x1x4) |
| x16 240x76x360 | 2 | 1x1x2 | 1x1x2 | 1x1x2 by 0.9 % |
| x16 | 4 | 1x1x4 | 2x1x2 | 2x1x2 by 3.5 % (vs 1x1x4) |

The picks match the Python model in `a028-gridpairs-lab-12900k-4` (`span.py`, `target_table.py`).
