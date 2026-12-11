# Module: stats

**Status:** not implemented · **Task:** T-016 · **ADR:** ADR-0006 (open)

## Purpose
Running statistics averaged over $x$, $z$ and time: $\langle U\rangle$, $\langle u'u'\rangle$ etc. Writes the profile CSV contract (`docs/validation-protocol.md` §3) and the wall shear stress / $u_\tau$.

## Interface
_To be written by T-016 once ADR-0006 is accepted. Keep it small, and document memory ownership and
which calls are MPI-collective._

## Algorithm
_Math in LaTeX, with references to kb cards._

## Performance notes
_Expected bytes and flops per cell, messages per call, and measured numbers (run records)._

## Tests
_What `tests/test_stats.cpp` checks and why that is enough._

## Open questions
- sampling frequency vs cost
- symmetry folding done here or in post-processing
