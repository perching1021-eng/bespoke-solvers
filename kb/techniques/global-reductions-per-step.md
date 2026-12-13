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

## Multigrid route (A-037, 2026-12-13): 7 global reductions per step, 3 possible
Since ADR-0009, ours does **7 global all-reduces per step** (read from the code):
- 1 CFL max (`time.cfl_every 1`);
- 3 bulk-velocity sums (flow-rate forcing, one per RK stage, `Channel::step`);
- 3 multigrid mean shifts (one per solve with fixed cycles, `PoissonMG`).

mpicount at 4 ranks also counts the agglomeration gathers, scatters and coarsest all-gather (19.3–25.3 collectives per step,
`o017-v9-calib-lab-12900k-2`). Those are small-group collectives; see [mg-agglomeration-schedule](mg-agglomeration-schedule.md).

**Fusion to 3 per step (synchronous, no lag):**
- **The mean shift goes into the bulk sum.** A constant added to $p$ has zero gradient, so the velocity correction does not depend on
  the shift. Defer applying it, and sum `topSum` together with the bulk sum in one `gSumN` per stage. That makes 3 → 0 extra.
- **The CFL max goes into stage 3's reduction.** The next step's CFL is computed from the end-of-step velocity, which is
  $u + s$ after the uniform bulk shift $s$. The shift is not known locally before the reduction, so reduce two local maxima instead:
  $m_\pm = \max_\text{cells}(\pm u/\Delta x + |v|/\Delta y + |w|/\Delta z)$. Then
  $\text{CFL}/\Delta t = \max(m_+ + s/\Delta x,\; m_- - s/\Delta x)$ exactly, by $|a| = \max(a, -a)$.
  One all-reduce with a user-defined op (sum on the bulk entry, max on $m_\pm$) replaces two.
- **Counts:** global collectives per step **7 → 3 (−57 %)** at every $p$, which is −4 to −6 % of the critical-path rounds at
  $3\cdot10^5$–$10^6$ (each all-reduce is $\lceil\log_2 p\rceil$ = 19–20 rounds). Messages and bytes are unchanged (`a037-comm-counts-v9`).
- **Results:** the same up to rounding ($\Delta t$ in the last bits), so this needs a round-off-level accuracy check, not a full gate set.

Lagged variant: A-010 (CFL from the previous step via `MPI_Iallreduce`) hides the CFL reduction instead of fusing it. Fusion removes it
outright without a lag, so it supersedes A-010 on the multigrid route.
