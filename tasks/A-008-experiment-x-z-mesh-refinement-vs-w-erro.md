---
id: A-008
title: Experiment: x/z mesh refinement vs w' error (ADR-0007 gate risk found in O-007)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395
depends: []
created: 2026-12-11 by aniruddh
updated: 2026-12-12
---

## Why
O-007 found a gate risk (first steady half of the consistent pimpleFoam run).
- ADR-0007 requires $\varepsilon_q(\text{ours}) + 2\sigma_q \le \varepsilon_q(\text{OF}) + 0.01$ for every $q$.
- On $w'^+$: pimpleFoam has $\varepsilon = 0.148$; ours has 0.201 at $\Delta t$ 0.2 and 0.211 at 0.3. So we fail on $w'^+$.
- Our $w'^+$ is ~15 % below MKM through the buffer and log layers. In dimensional units the two codes' $w'$ are close. pimpleFoam's
  $w'^+$ looks better because its $u_\tau$ is 12 % low.
- The grid is free under the hold-out rule (`grid.nx/ny/nz`), and ADR-0005 counts grid size fairly. So the cheapest fix is a finer mesh
  in $z$ (and perhaps $x$), if its extra cost stays well below the speed margin.

## Plan
1. Same box and $y$ grading. Meshes:
   - $40\times50\times60$ ($\Delta z^+ \approx 13$ instead of 26);
   - $80\times50\times60$ ($\Delta x^+ \approx 20$ as well).
2. Start from laminar + noise, $\Delta t = 0.3$. Discard the transient (check $u_\tau$ in the log), then average over ≥ 2000 time units
   with halves.
3. Compare all five $\varepsilon_q$ and $\mathrm{Re}_\tau$ with the stock-mesh record `a006-dt0-3` and with pimpleFoam's bar (O-007/T-004).

## Done when
- Run records for both meshes.
- A note on which mesh (if any) passes every quantity against the OpenFOAM bar, and at what cost in cells (the cost per step scales
  roughly with the cells).
- The result feeds T-004 and the scorecard configuration.

## Notes log
- 2026-12-11 17:30 UTC aniruddh: created
- 2026-12-11 17:30 UTC aniruddh: claimed
- 2026-12-11 17:31 UTC aniruddh: running: results/a008/run.sh (PID 901721): z2 (40x50x60) and x2z2 (80x50x60), laminar+noise, dt 0.3, 13333 steps, stats from step 5000; outputs results/a008/{z2,x2z2}/, logs *.stdout; binary results/build-main (main 74d1d97)
- 2026-12-11 17:43 UTC aniruddh: z2 done (record a008-z2). Running: z2 at dt 0.2 from z2's t=4000 field (PID 904873, results/a008/z2-dt02), to check the CFL caveat; x2z2 still running.
- 2026-12-11 18:01 UTC aniruddh: x2z2 at dt 0.3 recorded (a008-x2z2-dt03) but NOT dt-converged (max CFL 2.1). Running x2z2 at dt 0.17 from its end (PID 908594, results/a008/x2z2-dt017, ~35 min). z2 converged: a008-z2-dt02 (Re_tau 405.4, all eps well inside the provisional OF bar).
- 2026-12-11 18:20 UTC aniruddh: claimed -> review -- Done. Records: a008-z2 (40x50x60, dt 0.3, CFL 1.5), a008-z2-dt02 (dt 0.2: Re_tau 405.4; eps U+ .065 u' .063 v' .060 w' .068 uv .021), a008-x2z2-dt03 (NOT dt-converged), a008-x2z2-dt017 (Re_tau 388.0; eps .021 .018 .078 .072 .021). Both refined meshes pass the provisional OF bar (o007-of-consistent); stock mesh fails w'. Cheapest passing: 40x50x60. Summary in docs/reports/openfoam-baseline-scrutiny.md §7 (PR #15). Please sign off.
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
