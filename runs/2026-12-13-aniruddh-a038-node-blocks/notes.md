# A-038: node-aware placement (run.node_blocks): validation

Branch `aniruddh/A-038-node-blocks`. Card `kb/techniques/node-aware-halo-placement.md`. Counts from record `a037-comm-counts-v9b`.

## What it does
- **Placement.** Each node gets a compact block of the process grid. The block is the one that tiles the grid with the fewest off-node neighbour messages.
- **Mechanism.** `MPI_Comm_split(world, 0, key)` orders the ranks node by node, then `MPI_Cart_create(reorder 0)`. Cartesian ranks keep their coordinates; only the process holding each one changes. So every sum keeps its order, and results are **bitwise** the same.
- **Nodes.** Real nodes come from `MPI_COMM_TYPE_SHARED`, with a uniformity check. Virtual nodes of N consecutive ranks come from `run.node_size N`.

## Evidence
### Job 368 (lab-4, 53cfa46)
FAILED to build. `test_procgrid`: a lambda's `r` shadowed `main`'s `r`, and `-Wshadow` is an error. Fixed in 54ed214.

### Job 369 (lab-4, 54ed214)
**ctest 12/12.**
- `test_procgrid` passes:
  - block choice;
  - off-node counts against the card's formula: 24x1x96 at 48 per node gives 6x8, 28 of 192, against the default's 98 of 192;
  - the mapping is a bijection, and world rank 0 keeps rank 0.
- restart_test `node-blocks` passes on np 4 and np 6 with virtual nodes of 2: bitwise.

**x16 np 8** (160x50x192, multigrid 2x1x4 auto), 40 steps from laminar:

| run | placement (log) | off-node neighbour messages per exchange |
|---|---|---|
| on (virtual nodes of 4) | blocks 2x1x2 per node | **8 of 32** (25 %) |
| off (virtual nodes of 4) | default order | 16 of 32 (50 %) |
| real (one node of 8) | blocks 2x1x4 = the whole grid (identity) | 0 of 32 |

- `restart.bin`: on vs off **IDENTICAL**; on vs real **IDENTICAL**.
- The message count per step is unchanged at 1084.2: placement moves messages on-node, it does not remove them.

### Job 376b (lab-2, ad1242d: on by default in the solver)
**ctest 12/12**, with test_procgrid and restart_test node-blocks passing. x16 np 8, 40 steps from laminar, `restart.bin`:
- FFT 1x1x8, virtual nodes of 4, blocks vs off: IDENTICAL. Here the block 1x1x4 is the default order.
- multigrid on one real node, default (on) vs false: IDENTICAL. Blocks 2x1x4 is the identity, 0 of 32 messages off-node.
- multigrid with virtual nodes of 4, default vs false: IDENTICAL. 8 of 32 messages off-node against 16 of 32.
- multigrid, real-node default vs virtual-node default: IDENTICAL.

### Job 376d (lab-2, ad1242d)
FFT on a **1x2x4** grid (y-pencil transposes on 2-D sub-communicators), virtual nodes of 4.
- Blocks 1x2x2 against the default 1x1x4 strip: a real remap, though the off-node count is the same here (8 of 24).
- `restart.bin`: IDENTICAL.

## Claim
- Off-node neighbour messages per exchange are counted from the log; results are bitwise the same.
- At the target (48 ranks per node ASSUMED, O-002; 24x1x96 grid): 28 of 192 against 98 of 192, **−71 %** (test_procgrid; the card's formula).
- No time claim. Any gain at scale is PROJECTED, with the network ASSUMED.
