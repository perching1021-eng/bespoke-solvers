---
id: A-006
title: Experiment: largest accurate time step / CFL-adaptive dt (card cfl-limited-time-step)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-11 by aniruddh
updated: 2026-12-12
---

## Goal
Find the largest time step at which channel395 still meets the accuracy bar. ADR-0005 counts $\Delta t$ fairly (cost per eddy turnover at
matched accuracy), so a larger stable and accurate $\Delta t$ is a direct speedup at every scale and on every machine. It is portable
(CLAUDE.md rule 10).

## Evidence so far
- We run at $\Delta t = 0.2$, the OpenFOAM tutorial value.
- The logged convective CFL ($\Delta t \sum_i |u_i|/\Delta x_i$) is 0.55–0.75 with WALE (run record o006-halves-new-scheme log) and up
  to 0.92 without SGS.
- The low-storage RK3 limit on the imaginary axis is $\sqrt3 \approx 1.73$. The explicit-diffusion limit is far away (design doc §4,
  $\Delta t \approx 2$).
- Card: kb/techniques/cfl-limited-time-step.md (O-011 slice 3).

## Plan
1. Restart from the developed field (results/a001/new/restart.bin, $t = 4000$, 2 ranks), the same one as the $\Delta t = 0.2$ reference
   (o006-halves-new-scheme).
2. Sweep $\Delta t \in \{0.3, 0.4, 0.5\}$:
   - discard 500 time units;
   - statistics over 2000 time units, sampled every ~2 time units;
   - halves for $\sigma$.
3. Compare $\varepsilon_q$ and $\mathrm{Re}_\tau$ with the $\Delta t = 0.2$ reference. A $\Delta t$ is acceptable if every
   $|\varepsilon_q(\Delta t) - \varepsilon_q(0.2)|$ is within $2\sqrt{\sigma_q(\Delta t)^2 + \sigma_q(0.2)^2}$ and the run stays stable
   (CFL below ~1.6 throughout).
4. If one passes: adaptive $\Delta t$ at a target CFL (config `time.cfl`), so the step follows the flow rather than a hand-picked constant.

## Done when
- One run record per $\Delta t$, a table in the PR or a report, and a DECISION on the default $\Delta t$ / target CFL.
- If the default changes, the solver README and `config/default.ini` are updated.
- Accuracy only, so no quiet machine is needed. Timing per step does not change with $\Delta t$.

## Notes log
- 2026-12-11 17:14 UTC aniruddh: created
- 2026-12-11 17:15 UTC aniruddh: claimed
- 2026-12-11 17:15 UTC aniruddh: running: results/a006/sweep.sh (PID 896438), dt 0.4, 0.5, 0.3 from results/a001/new/restart.bin (t=4000, 2 ranks), binary results/build-main (main 74d1d97); log results/a006/sweep.log; outputs results/a006/dt*/
- 2026-12-11 17:29 UTC aniruddh: PR #13: default dt 0.3 (sweep done: run records a006-dt0-3/-4/-5). Remaining under A-006: CFL-adaptive dt (target max CFL ~1.2), before O-001.
- 2026-12-11 17:29 UTC aniruddh: claimed -> review -- PR #13 (default dt 0.3; run records a006-dt0-3/-4/-5). Adaptive dt split into a new task.
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
