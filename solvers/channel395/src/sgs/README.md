# Module: sgs

**Status:** not implemented · **Task:** T-016 · **ADR:** ADR-0006 (open)

## Purpose
Subgrid-scale model for LES (or none, for coarse DNS / implicit LES), chosen to meet ADR-0003 at minimum cost.

## Interface
_To be written by T-016 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_sgs.cpp` checks and why that is enough._

## Open questions
- which model (Smagorinsky + van Driest, WALE, dynamic, none)
- filter width definition on the stretched grid
