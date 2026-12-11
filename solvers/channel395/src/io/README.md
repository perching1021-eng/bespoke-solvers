# Module: io

**Status:** not implemented · **Task:** T-016 · **ADR:** ADR-0006 (open)

## Purpose
Checkpoint and restart (bitwise reproducible on the same rank count), and occasional field output.

## Interface
_To be written by T-016 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_io.cpp` checks and why that is enough._

## Open questions
- format: raw binary per rank vs MPI-IO single file vs HDF5
- restart on a different rank count?
