# Overlap the pencil transposes with FFT and packing work (chunked non-blocking all-to-all)

- **Category:** 5, 6
- **Kind:** technique
- **Evidence level:** claimed (papers)
- **Novelty:** established (several FFT libraries; FLUPS, CROFT, and a 2015 pencil-FFT study)
- **Status:** idea
- **Predicted gain for channel395:** hides up to $\min(T_\text{comm}, T_\text{FFT+pack})$ of each transpose. At laptop scale both are small, and shared-memory
  all-to-alls leave little to hide. At scale the gain is bounded by the FFT and packing work available to hide behind, likely $\le$ 30 % of `poisson`. The basis is
  the same unmeasured transpose share as [distributed-tridiagonal-pcr](distributed-tridiagonal-pcr.md).

## Idea
Split each transpose into $m$ chunks (e.g. groups of $z$ planes). Post `MPI_Ialltoallv` for chunk $c+1$ while computing the 1D FFTs (and packing or unpacking)
of chunk $c$. With MPI progress (a progress thread, or regular `MPI_Test` calls), communication and computation overlap. Alternatively, one thread communicates
while others pack and FFT.

## When it applies (preconditions)
There is independent work on the data being moved (FFTs along the local direction, packing), and MPI makes asynchronous progress. The chunks must stay
large enough that the per-message latency does not dominate.

## Expected gain and why
It attacks exposed communication time (latency + bandwidth). The best case removes the smaller of the communication and computation times from the critical path.

## Costs and risks
Medium effort. The number of collective calls (and their latency) rises by a factor $m$. Progress behaviour depends on the MPI library (Open MPI 4/5 here),
so the gain is not portable. It also makes the `--mpicount` accounting harder to read. Bitwise identical results.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| FLUPS | not read | `MPI_Ialltoallv` vs persistent-request variants compared |
| CROFT | not read | comm thread + compute thread |

## How to measure it in our code
`poisson` and `transpose` timers, plus a run with injected latency (`--mpicount --inject-us 20`): exposure should drop if the overlap works.

## Used in our solvers
Not yet.

## References
- J.-B. Caprace, T. Gillis, P. Chatelain, "FLUPS – a flexible and performant massively parallel Fourier transform library", arXiv:2211.07777 (2022).
- CROFT, arXiv:2002.04896 (2020). Pencil FFT with non-blocking all-to-all, arXiv:1506.07933.
