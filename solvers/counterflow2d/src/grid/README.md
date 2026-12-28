# Module: grid

**Owner of last major change:** aniruddh · **Task(s):** O-026 · **ADR:** 0011

## Purpose
The uniform 2-D mesh, cut into one rectangular block per rank, and the halo exchange.

## Interface
```cpp
grid::Block b(comm, gnx, gny, px, py);   // px = py = 0: the process grid with the shortest halos. Collective
b.at(i, j);                              // index of a cell, or of its west and south faces; halo cells are -1 and nx, ny
b.exchange_y(f, components); /* ghosts in y */ b.exchange_x(f, components); /* ghosts in x */
```
A `Field` is a plain vector of one or more components, each `b.size()` long. All fields share one shape, so u, v and cell values use the same index. The caller fills
its boundary ghosts in y between the two exchanges. The x exchange sends whole columns, so corners arrive without extra messages.

## Performance notes
Two blocking pairs of messages per exchange, all components packed together. Overlap with interior work is not done yet; it matters once blocks are small (O-027).

## Tests
`tests/test_flow.cpp`: four ranks give one rank's flame to 1e-9. A wrong halo, corner or ghost fails it.
