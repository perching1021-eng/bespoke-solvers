---
tags: [draft, prof, questions]
---
# Draft: Teams message to Prof. Konduri (edit before sending)

> [!info] Superseded: Aniruddh sent his own version on Teams on 2026-12-10 (see [[journal]]). Kept for the extra questions.

> [!note] Editing notes (not part of the message)
> - Written by Claude, 2026-12-08, from [[00-assumptions-and-open-questions]]. Map: intro = Q3 (confirming "rework OpenFOAM's internals"), 1 = Q9 + A3, 2 = Q4, 3 = Q10 (scope), 4 = Q10 (metric) + Q5, 5 = Q9 (allocation), 6 = Q1 + Q2, 7 = Q7 + Q6. Q8 (the AT-stencil finding) is left out: better in person. When answers come back, move them to "Settled" there.
> - The intro paragraph is your recollection of the 2026-12-03 meeting. Correct it if I put it wrongly.
> - The candidates in question 2 are Claude's, from what is generally reported about OpenFOAM at large core counts; not verified in the source.
> - Plain text with no bold or LaTeX, so it pastes cleanly into Teams. Check the salutation: you call him "Prof. Konduri"; his papers list him as K. Aditya.

---

Hello Prof. Konduri,

Before I start on the channelFoam scaling work, I would like to confirm the objective precisely. My understanding from our meeting: OpenFOAM's channel-flow solver stops scaling at around 10,000 cores, partly because of poor data structures, and the goal is to rework OpenFOAM's internals so that it runs well on supercomputers with 100,000 or more cores. Is that right?

A few questions, so that I head in the right direction:

1. Target: strong scaling (the same problem on more cores), weak scaling (a bigger problem on more cores), or both? Which problem size and machine do you have in mind? For example, 1 billion cells on 100,000 cores is 10,000 cells per core, while 100 million cells is only 1,000 per core.

2. Which data structures did you mean? Candidates I have found so far: (a) data that grows with the number of cores on every core, such as per-processor tables or gathering to one rank and broadcasting back; (b) file I/O with one directory per core; (c) the linear solver: global reductions in every iteration, and the multigrid coarsest level on a few cores; (d) the face-based matrix format; (e) the processor-boundary exchange. Or something else, or should I find out by profiling?

3. Scope: may I change OpenFOAM's source freely, or should the changes be a separate library? Must the results stay identical to standard OpenFOAM?

4. Success: which number should improve (parallel efficiency at a given core count, the largest useful core count, or time per step), and by when? While I only have my laptop, would a calibrated performance model plus a prototype that reduces the global reductions per time step be a good first result?

5. Access: will I get an allocation on a large machine for testing, and roughly when?

6. Setup: which OpenFOAM: openfoam.com (ESI, latest v2606), openfoam.org (Foundation, latest 14), or foam-extend (which still has a channelFoam solver)? And the baseline case: the channel395 tutorial scaled up, or a case from your group (if so, could you share the case files)?

7. Is the 10,000-core limit from a specific cluster and case, with data I could compare against? And should I build on existing work such as exaFOAM or PETSc4FOAM?

Thank you,
Aniruddh
