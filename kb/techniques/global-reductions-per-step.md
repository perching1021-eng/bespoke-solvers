# Global reductions per time step (anti-pattern at scale)

- **Category:** 6 (synchronisation), 2 (linear solvers)
- **Kind:** anti-pattern
- **Evidence level:** verified (measured with an MPI call counter on pimpleFoam and on our solver, previous attempt, 2026-12-11)

## Idea
Every `MPI_Allreduce` is a global synchronisation. Its cost grows like $\alpha\log_2 P$, and every rank waits for the slowest one.
A Krylov or AMG pressure solve needs at least one reduction per iteration, plus residual norms, and a PISO step does several solves.
So the reduction count per step multiplies with the iteration counts.

## When it applies
Any code with iterative global solves inside the time step: general unstructured CFD (OpenFOAM: 394.5 Allreduce per step on
channel395 at 60k cells and 4 ranks). It can be avoided when the problem allows a direct solve with only neighbour or transpose
communication (two periodic directions: FFT + tridiagonal), or communication-avoiding or pipelined Krylov methods.

## Expected gain and why
On a laptop it barely shows (shared memory). At $10^4$–$10^5$ ranks with $\alpha \approx 2$–$5\,\mu$s it can cost
$395 \times 5\,\mu\text{s} \times 17 \approx 34$ ms per step from latency alone. That exceeds the whole compute time of a well-decomposed step.

## Costs and risks
Replacing iterative solves usually means specialising (FFT needs uniform periodic directions), and trading reductions for
all-to-alls, which have their own scaling limit (see [fft-tridiagonal-poisson](fft-tridiagonal-poisson.md)).

## Where seen
| Code | Where | Notes |
|---|---|---|
| OpenFOAM v2606 pimpleFoam | `lduMatrix::solver::normFactor` (2 reductions per solve), GAMG/PCG iterations, `meanVelocityForce::correct` (2 sums per call, 3 calls per step) | 394.5 Allreduce/step measured |
| our solver | `chan::Channel` flow-rate correction | 3 reductions/step |

## How to measure it in our code
`bench/run_scaling.py --mpicount`: the `collective` calls per step. `--inject-us 20` shows how exposed they are (ADR-0007).

## Used in our solvers
Avoided by design in `solvers/channel395` (ADR-0006 candidate).
