---
tags: [openfoam, mpi, notes]
---
# 02 · How OpenFOAM runs in parallel

> [!tip] New to MPI? Read [[00-background-primer]] Part B first.

**Model:** pure MPI, domain decomposition. `decomposePar` splits the mesh into `processor*/` subdomains (methods: `scotch`, `simple`, `hierarchical`, ...). Faces shared between subdomains become **processor patches**: halo exchange happens through boundary conditions on those patches.

## Two kinds of communication
| kind | where | cost model | scales with |
|---|---|---|---|
| **point-to-point halo** | every SpMV in a linear solver; every `correctBoundaryConditions()` after `fvc::grad`, `interpolate`, ... | $\alpha+\beta m$ per message, a few neighbours | subdomain *surface* |
| **global reduction** | every dot product / residual norm in PCG, GAMG, BiCGStab; `gSum`, `gMax` (Courant number, continuity errors, mean-velocity force) | $\approx\alpha_r\log_2P$ **plus waiting for the slowest rank** | number of ranks |

Each Krylov iteration does one or two SpMVs (halo) and two or three reductions. Tens to hundreds of iterations per pressure solve, times `nCorr` solves per step: the **number of reductions per step** is the quantity that hits the 10k-core wall ([[05-scaling-wall-10k-cores]]).

## A subtle one: preconditioners are processor-local
OpenFOAM's DIC/DILU preconditioners and Gauss–Seidel smoothers work **within** each subdomain and treat processor-patch coupling explicitly, i.e. block-Jacobi-like across ranks. More ranks therefore means a weaker preconditioner and **more iterations per solve**. Part of the "bad scaling" is this, not communication speed. `parse_logs.py` reports pressure iterations per step for exactly this reason.

## Data structures to know (the prof's "bad data structures")
- **LDU matrix** (`lduMatrix`): diagonal + upper + lower coefficient arrays, indexed by *faces* through `lowerAddr`/`upperAddr`. SpMV loops over faces with indirect access, which is memory-bound with irregular reads ([[03-roofline]]).
- **Processor interfaces** (`processorLduInterface`, `processorFvPatchField`): the halo machinery. Each patch exchanges separately, with buffers and (de)serialisation.
- **Field algebra temporaries**: `tmp<Field>` everywhere, so many expressions stream entire fields through memory more than once.

Source paths: [[reading-guide/openfoam-source-map|source map]].
