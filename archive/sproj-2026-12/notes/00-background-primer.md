---
tags: [primer, background, notes]
aliases: [primer, background]
---
# 00 · Background primer, from UMC-202 to this project

Written for: numerical methods = UMC-202 only, **zero** parallel programming, **zero** roofline. Read this before notes 01–06. Each part ends with a small hands-on exercise; doing them beats reading.

---
## Part A · Numerics beyond UMC-202

**A1. PDEs → many ODEs.** Discretise space and a PDE becomes a big system of ODEs (the *method of lines*). Forward Euler on that system *is* the explicit scheme of the 2014 paper. Section 0 of the [[papers/README|supporting PDF]] works this through, including why $\alpha\Delta t/\Delta x^2\le\tfrac12$: it is UMC-202's Euler stability condition $|1+h\lambda|\le1$ applied to the stiffest eigenvalue.

**A2. Finite volume (what OpenFOAM uses).** Instead of approximating derivatives at points, integrate the PDE over each cell and use the divergence theorem. A volume integral of $\nabla\cdot\mathbf F$ becomes a **sum of fluxes through the cell's faces**:
$$\frac{d}{dt}\int_{V}u\,dV=-\oint_{\partial V}\mathbf F\cdot d\mathbf S\approx-\sum_{f\in\text{faces}}\mathbf F_f\cdot\mathbf S_f .$$
This is why OpenFOAM thinks in **faces**: each internal face connects an *owner* cell and a *neighbour* cell, and the matrix is stored face by face (the LDU format of [[02-parallel-openfoam]]).

**A3. Implicit time stepping → a linear system every step.** Explicit methods need tiny $\Delta t$, because diffusion is stiff. Implicit methods (backward Euler) allow large $\Delta t$ but require solving $A\mathbf x=\mathbf b$ every step. In 3D, $A$ has $10^6$–$10^9$ unknowns but only about 7 nonzeros per row (sparse). Gaussian elimination is far too expensive, so iterative methods are used.

**A4. Iterative solvers, the ladder from UMC-202.**
1. **Jacobi / Gauss–Seidel** (you know these): cheap sweeps, but they kill only *wiggly* error. Smooth error dies very slowly.
2. **Conjugate Gradient (CG)**, for symmetric positive definite $A$, like the pressure equation: each iteration minimises the error in the $A$-norm over a growing subspace. Each iteration needs **one matrix–vector product and two dot products**. In parallel, every dot product is a **global sum over all ranks**, which matters later.
3. **Preconditioning**: solve $M^{-1}A\mathbf x=M^{-1}\mathbf b$ with $M\approx A$ but cheap to invert (OpenFOAM: DIC, an incomplete Cholesky). This cuts the iteration count.
4. **Multigrid (GAMG)**: smooth on the fine grid (Gauss–Seidel kills wiggles), move the remaining *smooth* error to a coarser grid where it looks wiggly, solve there, and correct. Recursively applied, it needs nearly grid-independent iteration counts.

**A5. Pressure–velocity coupling in one sentence.** Incompressibility ($\nabla\cdot\mathbf u=0$) has no time derivative. So each step guesses $\mathbf u$ from momentum, then solves a **Poisson equation for $p$** that makes $\mathbf u$ divergence-free (PISO/PIMPLE, [[01-channelfoam-overview]]). That Poisson solve is the expensive, globally coupled part.

**A6. LES in one sentence.** Resolve the large turbulent eddies on the grid and model the small ones with an extra viscosity $\nu_{\mathrm{sgs}}$.

> **Exercise A:** in Python, solve the 1D Poisson equation $-u''=f$ with $N=1000$ using Jacobi, then CG (code it yourself, about 15 lines). Count the iterations of each to reach $10^{-8}$. You will see why nobody uses Jacobi alone.

---
## Part B · Parallel programming from zero

**B1. Why parallel?** One core can't hold or process $10^9$ cells fast enough, so the mesh is split across many cores.

**B2. Two models.**
- *Shared memory* (threads, OpenMP): many cores see the same RAM. It is limited to one machine.
- *Distributed memory* (processes, **MPI**): each process (**rank**) has private memory, and they cooperate only by sending messages. It scales to whole supercomputers. **OpenFOAM is pure MPI.**

**B3. The MPI vocabulary you need.**
| call | what it does | analogy |
|---|---|---|
| `MPI_Comm_rank/size` | who am I, how many of us | roll call |
| `MPI_Send` / `MPI_Recv` | blocking point-to-point message | phone call: both must be on the line |
| `MPI_Isend` / `MPI_Irecv` + `MPI_Wait` | non-blocking: start it, do other work, wait later | text message |
| `MPI_Allreduce` | combine one value from every rank (sum, max) and give the result to all | a class vote: nobody leaves until everyone has voted |
| `MPI_Barrier` | everyone waits for everyone | |

**B4. Domain decomposition and halos.** Each rank owns a chunk of cells. Stencils at the chunk edge need the neighbour's values, so every step ranks exchange edge values into **halo (ghost) cells**. Diagram: the hero figure of the [[papers/README|supporting PDF]].

**B5. Cost model.** A message of $m$ bytes costs about $\alpha+\beta m$: latency $\alpha$ (about 1 µs on a good network, less in shared memory) plus bandwidth time. An Allreduce over $P$ ranks costs about $\alpha\log_2P$ **plus waiting for the slowest rank**. That waiting, multiplied by thousands of reductions per step, is the 10k-core wall ([[05-scaling-wall-10k-cores]]).

**B6. Scaling vocabulary.** *Strong scaling*: fixed problem, more ranks, hope for $T\propto1/P$. *Weak scaling*: problem grows with ranks, hope for constant $T$. *Speedup* $S=T_1/T_P$, *efficiency* $E=S/P$. *Amdahl's law*: a serial fraction $f$ caps the speedup at $1/f$. *Load imbalance*: one slow rank slows everyone at the next synchronisation.

> **Exercise B (the best one-week investment):** in C with MPI on your laptop, write (1) hello-world with ranks; (2) ping-pong between 2 ranks timing $\alpha$ and $\beta$; (3) the 1D heat equation split over $P$ ranks with halo exchange; (4) **make (3) asynchronous**: use `MPI_Isend/Irecv` and, instead of waiting, compute with whatever halo arrived last. That is the 2014 paper running for real, and you can measure its error against the theory. Ask Claude Code to scaffold it with you, not for you.

---
## Part C · Roofline from zero

**C1. Two speeds.** A core can do arithmetic at some peak rate $P_{\text{peak}}$ (flops/s), and memory can deliver data at some bandwidth $B$ (bytes/s). Either can be the bottleneck.

**C2. Arithmetic intensity.** For a piece of code,
$$I=\frac{\text{floating-point operations}}{\text{bytes moved to/from main memory}}\quad[\text{flop/byte}].$$
Example, the triad `a[i] = b[i] + s*c[i]`: 2 flops; reads `b[i]`, `c[i]` and writes `a[i]`, i.e. 3 × 8 = 24 bytes. So $I=2/24\approx0.083$.

**C3. The roofline.** You cannot compute faster than the peak, and you cannot compute faster than the data arrives:
$$P_{\text{attainable}}=\min\big(P_{\text{peak}},\ I\cdot B\big).$$
On a log–log plot this is a slanted line (memory-bound) that hits a flat roof (compute-bound) at the **ridge point** $I^*=P_{\text{peak}}/B$.

![[assets/roofline-illustration.png]]

*(Illustrative numbers, not your laptop: measure yours with `bench/bw_triad.c`.)*

**C4. Reading it.** Left of the ridge: buying faster cores does nothing, so **move fewer bytes** (smaller data types, reuse data from cache, fuse loops). Right of the ridge: vectorise and use all the FMA units. OpenFOAM's sparse kernels sit around $I\approx0.16$, far left, so **memory bandwidth decides its single-node speed** ([[03-roofline]]). Matrix multiply with cache blocking sits far right. If your December matrix-multiplier project measures naive vs blocked versions, you will see a kernel move along the $x$-axis: the clearest roofline lesson there is.

**C5. Caches, briefly.** Between the core and RAM sit small fast caches (L1 ~32–48 KB, L2 ~1–2 MB, L3 ~10–30 MB). Data reused while still in cache costs no DRAM bandwidth. "Bytes moved" in $I$ means bytes from DRAM, after cache reuse.

> **Exercise C:** compile `bench/bw_triad.c`, run it with 1 thread and with all cores, and put both numbers in [[journal]]. Then estimate your laptop's $P_{\text{peak}}$ and draw *your* roofline. Your i5-12450H is hybrid, so add the two core types: $P_{\text{peak}}\approx4\,f_P\cdot16+4\,f_E\cdot8$ flop/s, with $f_P$, $f_E$ the all-core clocks of the P- and E-cores (AVX2+FMA gives 16 double-precision flops/cycle on a P-core, about 8 on an E-core: assumption A8). Where does the ridge point sit?

---
## Suggested reading (only when needed)
- LeVeque, *Finite Difference Methods for ODEs and PDEs* (SIAM 2007): stability and accuracy, chapters 9–10.
- Moukalled, Mangani & Darwish, *The Finite Volume Method in CFD* (Springer 2016): written around OpenFOAM.
- Saad, *Iterative Methods for Sparse Linear Systems* (free PDF from the author): CG and preconditioning.
- Briggs, Henson & McCormick, *A Multigrid Tutorial* (SIAM): short and visual.
- Hager & Wellein, *Introduction to High Performance Computing for Scientists and Engineers*: roofline, caches, MPI basics.
- Williams, Waterman & Patterson, "Roofline", *Commun. ACM* 2009: the original 10-page paper.
