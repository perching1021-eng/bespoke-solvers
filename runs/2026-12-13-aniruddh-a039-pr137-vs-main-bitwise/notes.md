# A-039 stage 1 (PR #137) vs main: rounding check (orch, 13:35 UTC)

Question: does `lerp2` (explicit `std::fma` in every prolongation) change the rounding of the default build against main (v7's solver)?

Job 370 on lab-2, 2026-12-13 13:50 UTC. Release, `-march=native` (the default), warnings as errors. Builds of main 7d496b3 and of the PR tip 2570d02.
v7 keys (mg, zero guess, tol 0, 2 cycles, mixed). 40 steps from laminar, CFL 1, `restart.bin` compared with `cmp`.

| case | layout | main vs PR gi true (default) | main vs PR gi false |
|---|---|---|---|
| stock 40x50x48, np 4 | 1x1x4 auto | IDENTICAL (0 of 384000 words differ) | IDENTICAL |
| x16 160x50x192, np 8 | 2x1x4 auto | IDENTICAL (0 of 6144000 words differ) | IDENTICAL |

The PR build is doing its thing: per step on rank 0, 163.1 vs 175.1 halo exchanges (stock) and 235.1 vs 259.1 (x16).

Reading: in a native build with FMA hardware, GCC's default `-ffp-contract=fast` already formed `fma(w1, a, w2*b)` in main, so `lerp2` only pins what the compiler did.
A generic build (`-DCH395_NATIVE=OFF`, no FMA instructions: software `std::fma` in the PR, no contraction in main) would round differently from main. That build was not compared with main; it is not a target build (CLAUDE.md rule 10: `-march=native`).
