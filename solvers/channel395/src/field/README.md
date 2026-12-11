# Module: field

**Status:** not implemented · **Task:** T-012 · **ADR:** ADR-0006 (open)

## Purpose
Field storage: flat, 64-byte-aligned, SoA arrays with halo padding, and the indexing functions every kernel uses. This module is where the data layout decision lives.

## Interface
_To be written by T-012 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_field.cpp` checks and why that is enough._

## Open questions
- index order (which direction is unit-stride)
- halo width (depends on stencil width)
- single vs double precision for some fields
