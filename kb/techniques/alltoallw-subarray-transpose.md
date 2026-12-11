# Transposes without explicit packing: MPI_Alltoallw with subarray datatypes (and persistent MPI-4 requests)

- **Category:** 4, 5
- **Kind:** technique
- **Evidence level:** claimed (paper)
- **Novelty:** established (Dalcin, Mortensen & Keyes 2019; mpi4py-fft); the persistent variant `MPI_Alltoallw_init` is MPI-4 (recent; not available in every MPI)
- **Status:** idea
- **Predicted gain for channel395:** memory traffic. Our `Redistribution::exchange` (`src/core/transpose.cpp`) copies every element into a send buffer, and
  out of a receive buffer, around one `MPI_Alltoallv`: 2 extra read+write passes per transpose, 12 transposes per step. If the MPI library packs
  as fast as our loops, nothing changes; the paper reports parity or better against FFTW-MPI, P3DFFT and 2DECOMP&FFT. Expect a small gain at
  laptop scale (a few % of `poisson`); the main value is simpler code. Not measured.

## Idea
Describe each rank's send and receive pieces as `MPI_Type_create_subarray` views of the pencil arrays, and call one `MPI_Alltoallw`, so no user-side
pack or unpack loops are needed. With MPI-4, `MPI_Alltoallw_init` builds a persistent request once (the layouts are fixed) and `MPI_Start` reuses it every
transpose, which lets the library precompute schedules.

## When it applies (preconditions)
Fixed layouts (true: the decomposition never changes) and an MPI with efficient derived-datatype handling. Persistent collectives need MPI-4
(Open MPI 5 here; check the cluster's MPI version, O-002).

## Expected gain and why
It removes two copy passes over the transposed data, a memory-bandwidth gain. Whether it is real depends on the MPI library's datatype engine, which can be slower than
hand-written loops.

## Costs and risks
Low effort, and bitwise identical results. Performance portability risk across MPI libraries.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| mpi4py-fft | not read | the paper's implementation |

## How to measure it in our code
A `transpose` timer at 1, 2 and 4 ranks, with A/B runs of the two implementations (5 repeats, quiet machine, `/record-run`).

## Used in our solvers
Not yet. Current: explicit pack + `MPI_Alltoallv` (`src/core/transpose.cpp`).

## References
- L. Dalcin, M. Mortensen, D. E. Keyes, "Fast parallel multidimensional FFT using advanced MPI", J. Parallel Distrib. Comput. 128 (2019); arXiv:1804.09536.
- MPI 4.1 standard §7.13.6, persistent all-to-all (`MPI_Alltoallw_init`).
