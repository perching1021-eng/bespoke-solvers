# Module: grid

**Owner of last major change:** apratim · **Task(s):** O-026, O-036 · **ADR:** 0011

## Purpose
The uniform 2-D mesh, cut into one rectangular block per rank, and the halo exchange.

## Interface
```cpp
grid::Block b(comm, gnx, gny, px, py);   // px = py = 0: the process grid with the shortest halos. Collective
b.at(i, j);                              // index of a cell, or of its west and south faces; halo cells are -1 and nx, ny
b.exchange(f, components);               // all four sides at once, without corners
b.exchange(f, components, meanwhile);    // the same; meanwhile(c) runs for each component c while the messages travel
b.exchange_y(f, components); /* ghosts in y */ b.exchange_x(f, components); /* ghosts in x */   // with corners
```
A `Field` is a plain vector of one or more components, each `b.size()` long. All fields share one shape, so u, v and cell values use the same index. 
Use `exchange` for five-point stencils and for the pressure; it leaves the corner cells as they are. Where corners are read (velocity and viscosity in the shear stress), use the
pair: the caller fills its boundary ghosts in y between the two, and the x exchange sends whole columns, so corners arrive without extra messages.

## Performance notes
At most four messages per exchange, all components packed together. The messages of a call travel at the same time, so a rank waits once per `exchange` and twice per pair.
With `meanwhile` the caller computes what does not need the ghosts; after each component the messages are tested once, because many MPI libraries move them only inside a call.
Without neighbours it simply runs. Counts and projection: record `o036-halo`.

## Tests
`tests/test_flow.cpp`: four ranks give one rank's flame to 1e-9. A wrong halo, corner or ghost fails it. The corners of the scalars and the pressure, which are not exchanged, are set to NaN after every step.
