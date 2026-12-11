# Module: poisson

**Status:** not implemented · **Task:** T-014 · **ADR:** ADR-0006 (open)

## Purpose
Pressure Poisson solver for the projection step. Likely candidate: FFT in $x,z$ plus a tridiagonal solve in $y$ (see `kb/techniques/fft-tridiagonal-poisson.md`). Decided in ADR-0006.

## Interface
_To be written by T-014 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_poisson.cpp` checks and why that is enough._

## Open questions
- FFT library (FFTW3?) vs hand-written
- where transposes happen and how many per solve
- gauge fixing for the (0,0) mode
