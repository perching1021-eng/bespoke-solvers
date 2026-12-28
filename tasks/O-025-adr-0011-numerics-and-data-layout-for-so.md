---
id: O-025
title: ADR-0011: numerics and data layout for solvers/counterflow2d
status: done
owner: aniruddh
phase: p2b
module: docs/decisions
depends: [O-021]
created: 2026-12-28 by orch
updated: 2026-12-28
---

**Goal.** ADR-0011: the numerics and data layout of `solvers/counterflow2d`, before the code.
**Must cover.**
- Low-Mach or fully compressible equations, with the size of the difference from OpenFOAM's. The flow is about 0.1 m/s, so sound waves should not matter; show it.
- The pressure solve with varying density: Phase 1's multigrid assumed constant coefficients. Say what carries over and what does not.
- Inlets and outlets (Phase 1 was periodic), and how the domain boundary reacts to the gas expanding.
- Coupling of flow and chemistry (splitting scheme and its error). The fastest chemistry is about 10^5 times shorter than a flow step.
- Species transport: match OpenFOAM's model, or the reference is not the same problem.
- Parallel layout, with chemistry work balanced separately from the flow domain.
**Rule of two.** Copy from channel395 only what is needed; promote to `lib/` once both solvers really use it.

## Notes log
- 2026-12-28 14:17 UTC orch: created
- 2026-12-28 15:12 UTC aniruddh: claimed
- 2026-12-28 15:13 UTC aniruddh: claimed -> review -- PR #221 (protected; needs orch's approval). Record o025-split1d
- 2026-12-28 18:39 UTC aniruddh: PR #230: ADR-0011 to Accepted (protected; needs orch). Record o025-numerics-checks. Merge #229 first.
- 2026-12-28 20:17 UTC orch: review -> done -- #230 merged, ADR-0011 Accepted
