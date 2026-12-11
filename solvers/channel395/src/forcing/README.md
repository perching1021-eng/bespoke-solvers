# Module: forcing

**Status:** not implemented · **Task:** T-016 · **ADR:** ADR-0006 (open)

## Purpose
Mean pressure gradient $\Pi(t)$ that holds the bulk velocity $U_b$ constant (one global reduction per step or stage).

## Interface
_To be written by T-016 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_forcing.cpp` checks and why that is enough._

## Open questions
- controller form (exact flow-rate correction vs relaxation)
