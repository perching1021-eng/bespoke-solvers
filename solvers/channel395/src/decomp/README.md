# Module: decomp

**Status:** not implemented · **Task:** T-013 · **ADR:** ADR-0006 (open)

## Purpose
Domain decomposition and communication: rank topology (slab or 2D pencil), halo exchange (non-blocking, overlappable), and global transposes if the Poisson solver needs them.

## Interface
_To be written by T-013 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_decomp.cpp` checks and why that is enough._

## Open questions
- slab vs pencil (ADR-0006)
- MPI_Cart vs manual topology
- persistent requests or neighbourhood collectives
- transpose implementation: MPI_Alltoallv vs custom
