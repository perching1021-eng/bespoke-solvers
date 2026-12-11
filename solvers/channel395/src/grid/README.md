# Module: grid

**Status:** not implemented · **Task:** T-012 · **ADR:** ADR-0006 (open)

## Purpose
Coordinates and metrics: uniform periodic spacing in $x, z$ and a stretched wall-normal grid in $y$ (e.g. $\tanh$ clustering, or matched to the OpenFOAM grading for like-for-like runs). It provides cell faces and centres, spacings, and any staggered-grid offsets.

## Interface
_To be written by T-012 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_grid.cpp` checks and why that is enough._

## Open questions
- stretching function and its parameters (match OpenFOAM's `simpleGrading`, or choose our own at matched accuracy?)
- collocated vs staggered (ADR-0006)
- config keys: `grid.nx, grid.ny, grid.nz`, `case.Lx, case.Lz`
