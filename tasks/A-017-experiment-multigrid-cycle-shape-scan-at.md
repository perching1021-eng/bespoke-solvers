---
id: A-017
title: Experiment: multigrid cycle-shape scan at 2-cycle accuracy (config only): F and residual for V(1,1)x2, V(1,2)x2, W(1,1)x1, W(2,1)x1 vs V(2,1)x2
status: done
owner: aniruddh
phase: p1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-12 by aniruddh
updated: 2026-12-12
---

**Experiment (config only): multigrid cycle shape at the amended operating point** (orch's ranking 2026-12-12 19:58Z, item 1; card
`kb/techniques/halo-only-multigrid-pressure.md`).

- **Bottleneck:** at 2 fixed V(2,1) cycles per solve the solve costs $F$ = 1.32 FFT solves (np 5, `a012-mg-round3-m60x76x90-lab-12900k-2`),
  and the v4 projection is about parity (0.92–0.99) at $10^4$–$10^5$ ranks (`o017-layout-projection-v4`). A lower $F$ at the same residual
  lifts every ratio by $(1+\phi(F-1))$, $\phi$ = 0.281.
- **Change:** none in code. Shapes via `poisson.mg_cycle`, `mg_pre`, `mg_post`, `mg_max_cycles` (`mg_tol 0`): V(2,1)×2 (reference),
  V(1,1)×2, V(1,2)×2, W(1,1)×1, W(2,1)×1, V(2,1)×1 (context). V(2,1)×1 + W(1,1)×1 needs code (a per-cycle shape) and is not run.
- **Measurement:** A-015 build 9ac6742, lab-2, 60x76x90 from the scorecard restart, `time.cfl 1`, np 5 (1 x 1 x 5, one rank per P-core),
  300 steps (20 warm-up), 3 interleaved repeats; $F$ = `poisson_solve` timer / FFT's in the same job. One residual run per shape
  (`mg_tol 1e-14`, same cap, 100 steps) gives the relative residual after the cycles; max $|\nabla\cdot u|$ from the logs.
- **Adopt** a shape only if its residual is at most V(2,1)×2's (~2e-3) and its $F$ is lower beyond the repeat spread; then the shift check
  (4 runs vs FFT, as `a012-spread-m60x76x90`) before it becomes the operating point, and the projection is re-run.

## Notes log
- 2026-12-12 20:06 UTC aniruddh: created
- 2026-12-12 20:06 UTC aniruddh: claimed
- 2026-12-12 20:06 UTC aniruddh: queued lab-2 job 318b-X-a017-shapes-m2 (after 318 v3 timing, before 319); outputs results/a017-shapes on lab-2; ~10 min
- 2026-12-12 20:36 UTC aniruddh: claimed -> done -- rejected: no shape beats V(2,1)x2 at equal residual (a017-shapes-m60x76x90-lab-12900k-2). Card/shortlist update follows with A-016's result.
