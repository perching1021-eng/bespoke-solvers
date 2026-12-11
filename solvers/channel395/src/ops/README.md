# Module: ops

**Status:** not implemented · **Task:** T-012/T-015 · **ADR:** ADR-0006 (open)

## Purpose
Discrete operators: divergence, gradient, Laplacian, and the convective term, as fused loops over local blocks.

## Interface
_To be written by T-012/T-015 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_ops.cpp` checks and why that is enough._

## Open questions
- order of accuracy and conservation properties (ADR-0006)
- which loops to fuse (roofline: bytes per cell)
