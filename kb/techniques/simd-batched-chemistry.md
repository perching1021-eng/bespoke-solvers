# SIMD across cells for chemistry

- **Category:** 4
- **Kind:** technique
- **Evidence level:** claimed (papers)
- **Novelty:** recent
- **Status:** idea, second choice for O-024 (after the scalar kernel is correct)
- **Predicted gain for counterflow2d:** at most the vector width in doubles (4 for AVX2, 8 for AVX-512, 2 to 8 for SVE), less the work lost when cells in one
  vector need different step counts

## Idea
Chemistry couples nothing between cells, so $W$ cells advance together, one per vector lane. Every array becomes `[species][lane]`, and rates, Jacobian and
LU become straight-line loops over lanes. The loops are plain C++ with `#pragma omp simd`, so rule 10 holds (no intrinsics, $W$ set at compile time).

## When it applies (preconditions)
Same operations in every lane. The sparse LU qualifies because its pattern is fixed ([sparse-w-method-chemistry](sparse-w-method-chemistry.md)).
Exponentials and logarithms need a vector maths library or our own polynomial version.

## Expected gain and why
Attacks flops; the working set of one batch fits in L2, so memory bandwidth should not limit it. The loss is **divergence**: a batch
runs until its slowest cell finishes. Sorting cells by their last step count before batching limits this, and the same count feeds
[chemistry-load-balancing](chemistry-load-balancing.md).

## Costs and risks
Divergence is worst during ignition, which is part of the timed transient. Measure the lane efficiency (useful steps / lane steps)
separately for ignition and for the settled flame.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| accelerInt | arXiv 2205.05681 | OpenCL Rosenbrock solvers with pyJac Jacobians. Claimed 33–35× over built-in OpenFOAM on AVX2 at 1e-10/1e-6; that figure includes the Jacobian and solver changes, so it is not a SIMD gain. Divergence loss not quantified |
| Stone & Niemeyer | arXiv 1608.05794 | Rosenbrock SIMD on a host CPU, claimed about 2.5–2.7× |

## How to measure it in our code
Same states and tolerance with $W = 1$ and $W$ = the machine's width; report time per cell and lane efficiency, on lab-4 (AVX2) and host6 (AVX-512).

## Used in our solvers
Not yet.

## References
- Curtis, Niemeyer & Sung, arXiv 2205.05681. Stone & Niemeyer, arXiv 1608.05794.
