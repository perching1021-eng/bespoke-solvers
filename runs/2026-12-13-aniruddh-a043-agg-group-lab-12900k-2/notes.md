# A-043: multigrid merge groups of at least 4 per direction (`poisson.mg_agg_group`, opt-in)

Branch `aniruddh/A-043-mg-agg-group`, a793dfe + 5f1e230 (test 3j's rule). lab-2, jobs 389 (first run: test 3j's "fewer steps" rule
too strict on 2x1x3, mpicount not written) and 390 (fix; the record's numbers). Counts and bitwise checks only: np 16 uses E-cores, no timing.

## Equivalence (job 390)
- ctest 12/12 (warnings as errors). test_mg 3j passes on every layout: aggGroup 4 = default, difference 0.0 (FP64 and mixed, V and W,
  fixed cycles and warm solves), same cycle counts; agglomeration steps on rank 0 (test mesh 40x50x30): 2 vs 3 on 4x1x2,
  1 vs 2 on 1x1x6, 2 vs 2 on 2x1x2 and 2x1x3 (no group of 4 divides), 0 or 1 equal on the others.
- `restart.bin` after 40 steps (v7 multigrid keys, mixed): agg 4 vs 2 **IDENTICAL**, branch default vs main a674e2a **IDENTICAL**,
  agg 2 explicit vs main **IDENTICAL**, on x16 (160x50x192) 4x1x2 np 8 and 4x1x4 np 16, stock (40x50x48) 4x1x2 np 8 and 4x1x4 np 16.

## mpicount per rank per step (40 − 20 steps), agg 4 vs agg 2
| layout | Gather (= Scatter) mean | Gather max | Isend mean | Isend max (rank 0 chain) | Waitall max | multigrid span |
|---|---|---|---|---|---|---|
| x16 4x1x2 np 8 | 7.5 vs 9.0 (−17 %) | 12 vs 12 | 793 vs 856 (−7.4 %) | 856 vs 940 (−8.9 %) | 426 vs 468 | 1.006 vs 1.004 |
| x16 4x1x4 np 16 | 6.0 vs 7.5 (−20 %) | **6 vs 12 (−50 %)** | 772 vs 814 (−5.2 %) | **772 vs 940 (−17.9 %)** | 384 vs 468 | 1.023 vs 1.009 |
| stock 4x1x2 np 8 | 7.5 vs 9.0 (−17 %) | 12 vs 12 | 505 vs 568 (−11 %) | 568 vs 652 (−12.9 %) | 282 vs 324 | 1.10 vs 1.06 |
| stock 4x1x4 np 16 | 6.0 vs 7.5 (−20 %) | **6 vs 12 (−50 %)** | 484 vs 526 (−8.0 %) | **484 vs 652 (−25.8 %)** | 240 vs 324 | **1.375 vs 1.15** |

Allreduce unchanged (7). Gather bytes equal at np 8, lower at np 16 (18 000 vs 22 500: one gather instead of two in a chain).

- **Against the card** (`mg-agglomeration-schedule`): group collective calls fall as predicted in kind (−17 to −20 % mean at 8–16 ranks;
  the card's −40..−47 % is for 3e5–1e6 ranks with 7–8 steps). **Not predicted:** the critical-path rank's halo messages fall too
  (−9 to −26 %), because a level merged straight onto one rank (4x1x4 → 1x1x1) exchanges its ghosts locally, where the 2x2 chain kept an
  intermediate 2x1x2 level exchanging over MPI. **Cost:** the multigrid span rises (more coarse-level work on fewer ranks): +0.2 to +1.4 %
  on x16, +4 % / +20 % on stock (tiny blocks).
- Not projected: the model's multigrid term has no per-level rank count (communication is out of tonight's scope, orch 14:55 UTC).
  Default stays 2 (main's hierarchy); the option is for a cluster evaluation (O-002).
