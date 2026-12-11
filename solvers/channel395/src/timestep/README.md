# Module: timestep

**Status:** not implemented · **Task:** T-015 · **ADR:** ADR-0006 (open)

## Purpose
Time integration and pressure-velocity coupling: RK/IMEX stages, the projection, CFL-adaptive $\Delta t$.

## Interface
_To be written by T-015 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_timestep.cpp` checks and why that is enough._

## Open questions
- scheme (ADR-0006)
- implicit wall-normal diffusion?
- one Poisson solve per stage or per step
