---
tags: [levers, ideas, notes]
---
# 06 · Levers, from cheapest to deepest

For each lever: what it attacks, how you would **measure** the gain on a laptop, and the risk.

| # | lever | attacks | laptop evidence | risk / caveat |
|---|---|---|---|---|
| 1 | solver settings: GAMG vs PCG-DIC, `relTol` on non-final correctors, `nCorr`, `nNonOrthCorr 0` (orthogonal mesh) | iterations → fewer reductions | iterations/step and time/step | accuracy: validate mean profiles against DNS |
| 2 | decomposition: slab vs scotch, `renumberMesh` | halo size, cache locality | time/step, `mpicount` bytes | small effect on a box mesh |
| 3 | fixed $\Delta t$ (no Courant `gMax`), lagged mean-velocity force | 1–2 reductions per step | `mpicount` Allreduce/step | the paper's consistency trap ([[papers/README|2014 paper]] §3) |
| 4 | **pipelined / communication-hiding CG** (`MPI_Iallreduce` overlapped with SpMV) | latency of every reduction | blocked seconds in Allreduce | numerics: pipelined CG is less stable in finite precision |
| 5 | fuse reductions (one Allreduce for several dot products) | count of reductions | Allreduce/step | needs solver code changes |
| 6 | mixed precision, 32-bit labels, kernel fusion | bytes (roofline) | time/step at fixed iterations | precision side effects |
| 7 | asynchrony-tolerant treatment of explicit operators | halo waits | blocked seconds in Wait | finite-volume derivation needed; research-level |

**Suggested order:** 1–2 (learn the code, get a baseline), then 4/5 (the most "scaling" result you can show from a laptop), then 7 if the prof wants the asynchronous line.

> [!note] Existing work to check before reinventing
> The EU **exaFOAM** project (2021–2024, led by ESI) targeted OpenFOAM's scaling bottlenecks and published benchmarks in the OpenFOAM HPC Technical Committee repository. **PETSc4FOAM** plugs external solvers (including GPU AMG) into OpenFOAM. Ask the prof how the project should position itself against these.
