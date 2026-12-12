# Project charter

## Mission
Show that, for a *given* problem, a solver written from scratch and specialised to that
problem alone (a **bespoke** solver) can beat a general-purpose framework by a large and
honestly measured margin. "Beat" means time-to-solution and strong and weak scaling on parallel
architectures. In the process, build a catalogue of techniques, distilled from open-source
solvers, that turns "write a fast solver for problem X" into a repeatable procedure.

## Why bespoke can win
A general framework pays for generality on every time step:
- unstructured addressing even on a structured grid (indirect loads, poor vectorisation, poor cache use);
- iterative linear solvers that know nothing about the problem's symmetries (e.g. periodic directions where FFTs diagonalise the operator);
- abstraction layers, run-time selection and temporaries that allocate in the time loop;
- communication patterns designed for arbitrary decompositions, and global reductions inside Krylov iterations that throttle scaling at high core counts.

A bespoke solver can drop all of this when the problem allows it. The engineering question is
*which* specialisations pay off and how to find them systematically.

## Deliverables (overall)
1. One bespoke solver per problem, under `solvers/<case>/`, each validated and benchmarked against the framework baseline.
2. `kb/`: solver surveys plus a **technique catalogue** whose cards state *when* each trick applies.
3. Reports in `docs/reports/` that a supervisor can read in 10 minutes. Every number links to a run record.
4. Eventually, `kb/playbook.md`: the procedure for going from problem to bespoke solver.

## Phase 1 scope: `channel395`
- **Problem:** incompressible LES of turbulent plane channel flow at $\mathrm{Re}_\tau \approx 395$. Periodic in $x$ (streamwise) and $z$ (spanwise), no-slip walls at $y = 0, 2\delta$, driven to a constant bulk velocity. Spec: `cases/channel395/README.md`.
- **Baseline:** the openfoam.com `pimpleFoam` `LES/channel395` tutorial, as shipped.
- **Freedom:** any numerics (discretisation, grid, LES model, time integrator), as long as the statistics meet the accuracy bar (ADR-0003).
- **Hardware now:** two laptops (Aniruddh's has an 8-core Intel i5, 4 P-cores and 4 E-cores, 16 GB). IISc cluster access is expected after Phase 1 shows results, so large-core-count behaviour is *projected* with a calibrated model (task T-019).
- **Context:** the supervisor (Prof. Aditya Konduri, CDS, IISc) reports that channelFoam/OpenFOAM is bloated, uses poor data structures and scales badly beyond about $10^4$ cores. The long-term target is good behaviour around $10^5$ cores.

## Non-goals (Phase 1)
- General geometries, general boundary conditions, or a user-facing framework.
- GPU ports. These are a possible Phase 2 item; keep data layouts GPU-friendly, though.
- Beating DNS accuracy. The bar is set relative to the OpenFOAM baseline (ADR-0003).

## Success criteria (Phase 1)
1. The bespoke solver meets the accuracy bar of ADR-0003 for all listed statistics.
2. The speedup over OpenFOAM is measured as defined in ADR-0005, with run records: on one machine in Phase 1, labelled as not replicated, plus the build cross-check (ADR-0007 C.6 amendment, 2026-12-12).
3. Strong and weak scaling curves (1–8 ranks) for both codes, plus a model-based projection to $10^4$–$10^5$ cores with stated assumptions.
4. At least 4 solver surveys and at least 15 technique cards in `kb/`.
5. A Phase-1 report the supervisor can act on.

## Glossary
| Term | Meaning |
|---|---|
| $\mathrm{Re}_\tau$ | friction Reynolds number $u_\tau \delta / \nu$, with $u_\tau = \sqrt{\tau_w/\rho}$ and $\delta$ the channel half-height |
| wall units | $y^+ = y u_\tau/\nu$, $U^+ = U/u_\tau$ |
| strong scaling | fixed total problem size, more cores; ideal is time $\propto 1/p$ |
| weak scaling | fixed size *per core*, more cores; ideal is constant time |
| run record | the reproducible record of one measurement (`docs/performance-methodology.md` §6) |
| ADR | architecture decision record (`docs/decisions/`) |
| agent | one of the two Claudes; each has an id in `.agent` |
