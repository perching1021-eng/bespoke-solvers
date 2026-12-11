# GPU-resident pencil solver with GPU-aware transposes and an autotuned backend (cuDecomp-style)

- **Category:** 5, 4
- **Kind:** technique
- **Evidence level:** claimed (paper and library docs)
- **Novelty:** recent (cuDecomp and the GPU port of CaNS, 2022; few codes)
- **Status:** idea
- **Predicted gain for channel395:** node throughput (bytes: GPU memory bandwidth is several times a CPU socket's) and transpose bandwidth
  (NVLink inside a node). Not scoreable on the current target (CPU clusters, CLAUDE.md rule 10): later phase, if GPUs become a target.

## Idea
Keep every field on the GPU for the whole run. The stencil kernels, the batched 1D FFTs (cuFFT/rocFFT) and the batched tridiagonal
solves run on the device; the pencil transposes go GPU-to-GPU via CUDA-aware MPI, NCCL, NVSHMEM or the vendor equivalents. The
transpose library (cuDecomp) autotunes at start-up both the process grid and the communication backend, separately for transposes and
halos, because the best pairing was found to be strongly system-dependent. The PASC 2022 paper demonstrates this with an FFT-based
finite-difference solver for canonical turbulent flows (most likely CaNS; the record read does not name it). On GPUs the network share of a step grows further (compute is fast), so the communication cards
([node-aware-alltoall](node-aware-alltoall.md), [reduced-precision-transpose](reduced-precision-transpose.md),
[distributed-tridiagonal-pcr](distributed-tridiagonal-pcr.md)) gain weight; heFFTe reports its largest gains from FP32/FP16 messages on GPUs.

## When it applies (preconditions)
GPU nodes in the target, enough cells per GPU to fill it (roughly $10^6$–$10^7$; the stock mesh is $6\times10^4$, far too small for even
one GPU, so this is for refined meshes and weak scaling), and a GPU-aware MPI or NCCL.

## Expected gain and why
Per-node throughput rises roughly with the memory-bandwidth ratio of GPU to CPU nodes for this bandwidth-bound code; the all-to-all then
dominates even more. No number can be claimed for us until a GPU target exists.

## Costs and risks
High effort: a device memory model, kernels in a portable layer (OpenMP target, Kokkos, SYCL, or CUDA/HIP), FFT and tridiagonal
backends per vendor. Rule 10 asks for portable code, so vendor lock-in (CUDA-only) is a risk. Numerics unchanged (bitwise differences only).

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| cuDecomp | library docs | adaptive pencil decomposition for NVIDIA GPUs; autotunes grid and backend (MPI, NCCL, NVSHMEM variants) |
| FD solver in the PASC 2022 paper (likely CaNS) | paper | FFT-based FD solver for canonical turbulent flows on several GPU clusters; optimal backend + grid system-dependent |

## How to measure it in our code
Not now. When a GPU target exists: port `momentum` first and measure it against the CPU node with the roofline method; then transposes.

## Used in our solvers
Not used.

## References
- "Distributed-memory simulations of turbulent flows on modern GPU systems using an adaptive pencil decomposition library", PASC '22
  (2022), doi:10.1145/3539781.3539797. https://repository.tudelft.nl/record/uuid:f433d95a-6d16-4964-ab96-7d492373b2c1
- cuDecomp documentation, "cuDecomp: An Adaptive Pencil Decomposition Library for NVIDIA GPUs", including the autotuning page.
  https://nvidia.github.io/cuDecomp/
- S. Cayrols et al., "Mixed precision and approximate 3D FFTs" (ICL report), see [reduced-precision-transpose](reduced-precision-transpose.md).
