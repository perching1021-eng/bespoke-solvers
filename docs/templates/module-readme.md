# Module: <name>

**Owner of last major change:** <agent> · **Task(s):** T-xxx · **ADR:** ADR-xxxx

## Purpose
One or two sentences: what this module does and why it exists.

## Interface
```cpp
// The public functions/types other modules may call. Keep it small.
```
Preconditions, ownership of memory, MPI collectives (who must call them), thread-safety.

## Algorithm
The math (LaTeX), with references (kb cards, papers). Discretisation order. Data layout.

## Performance notes
Expected cost per call (flops, bytes moved, messages), the measured numbers (run records), and known bottlenecks.

## Tests
What `tests/test_<module>.cpp` checks and why that is sufficient.

## Open questions / TODO
