# Chemistry matrix in 32 bits, and batches wider than a vector

- **Category:** 4, 2
- **Kind:** technique (counterflow2d)
- **Evidence level:** accuracy measured in our code; times are indications from one laptop
- **Novelty:** the whole kernel in 32 bits is recent (2026); only the matrix of a W-method in 32 bits: not found in one search
- **Status:** prototype on branch `apratim/O-038-chem32`, waits for a clean timing. Record `2026-12-31-apratim-o038-chemistry-32-bits`
- **Predicted gain for counterflow2d:** at most 8 to 14 % of a whole GRI run on 200x80 with 4 ranks from 32 bits. Wider batches come on top, unknown on the target

## Idea
Two separate things, best measured separately:
1. **32 bits for the matrix.** A W-method keeps its order for any matrix near the Jacobian ([sparse-w-method-chemistry](sparse-w-method-chemistry.md)). So the Jacobian, its LU and the triangular solves can be in 32 bits. Rates, right-hand
   sides, error estimate and state stay in 64.
2. **More cells per batch than a vector has doubles** ([simd-batched-chemistry](simd-batched-chemistry.md)). Each entry of the sparse matrix costs an index load and a loop start, whatever the batch. A wider batch spreads that over more cells. It changes no result by itself.

They go together: with 32 bits a batch must hold twice the cells to fill the vectors, and its matrix takes the same bytes as before.

## When it applies (preconditions)
Many cells per rank, so that wide batches stay full. The matrix of a batch should stay in the first-level cache: 1393 entries for GRI, so 45 kB with 8 floats or 4 doubles per entry, 89 kB with twice that.

## Expected gain and why
Attacks flops and overhead per entry. Jacobian, LU and solves are 59 to 64 % of the kernel, so 32 bits save 30 % of it at most.
Measured on a laptop with 2 doubles per vector (GCC 16, stored states): 15 to 16 % less kernel time at equal batches. Batches of 4 and 8 cells instead of 2, all in 64 bits: 23 % and 35 to 36 % less.
**On AVX2 and AVX-512 the second effect should be smaller**, because a batch of one vector already holds 4 or 8 cells, and caches there are smaller than on this laptop.

## Costs and risks
- **Conservation:** the solves conserve the elements to 32-bit rounding only (4e-9 in the unit test, before 4e-15). In whole runs the element totals did not change in the printed digits.
- **Range:** without care nearly every LU made subnormal numbers, which are slow on many x86 CPUs. Entries too small to matter are set to zero.
- **No pivoting:** the smallest pivot was 0.998 of $1/(h\gamma)$, so safe here.
- **Idle lanes:** 4.9 % instead of 1.3 % with 500 cells per rank (100x40, 8 ranks) and batches of 4. It grows with ranks and with batch size.

## Where seen
| Code | File:function @ commit | Notes |
|---|---|---|
| MEDINA v2.0 / EMAC (Sophocleous et al. 2026, preprint) | paper | KPP Rosenbrock solvers on GPUs, all of the kernel in 32 bits. Claimed: about 30 % less chemistry time than in 64 bits; total mass per species within 0.004 %, but depleted species near the limit of 32 bits differ |

## How to measure it in our code
Four builds of the branch, same run, versions in turn (GRI, 200x80, 4 ranks). $n$ = doubles per vector of the machine:

| build | matrix | cells per batch |
|---|---|---|
| `-DCF2D_CHEM_MATRIX64=ON` | 64 bits | $n$, as in the frozen solver |
| the same and `-DCF2D_LANES=`$2n$ | 64 bits | $2n$ |
| default | 32 bits | $2n$ |
| `-DCF2D_LANES=`$2n$ | 32 bits | $4n$ |

Adopt 32 bits if the third beats the **second**, not only the first, by at least 5 % of the whole run.

## Used in our solvers
Not in `main`. 32-bit transport stages are (A-077).

## References
- Sophocleous, Kirfel, Taraborrelli & Christoudias, *GPU-accelerated atmospheric chemical kinetics using single precision in the ECHAM/MESSy (EMAC) model v2.55 with MEDINA v2.0*, EGUsphere preprint egusphere-2026-2389.
