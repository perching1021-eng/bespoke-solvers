---
id: A-009
title: OpenFOAM tuned variant: fair-best pimpleFoam settings (dt/Co, ddtCorr, correctors), accuracy + quiet-machine cost
status: done
owner: aniruddh
phase: 1a
module: cases/channel395/openfoam
depends: [O-007]
created: 2026-12-11 by aniruddh
updated: 2026-12-12
---

## Why
Split from O-007. A fair comparison should also show pimpleFoam with sensible non-stock settings, not just the tutorial ones.
- O-007 (docs/reports/openfoam-baseline-scrutiny.md §3) found that:
  - $\Delta t$ 0.1 vs 0.2 changes $\mathrm{Re}_\tau$ by +1 %;
  - `ddtCorr false` changes it by +2 %;
  - tight coupling and no-SGS results are pending (appended to O-007's PR).
- On the speed side, a larger $\Delta t$ (Co > 1 with PIMPLE outer correctors) or fewer correctors could make OpenFOAM cheaper per eddy
  turnover.

## Plan
1. Accuracy (busy machine is fine):
   - start from the o007-consistent run's settings;
   - try $\Delta t$ 0.3 / 0.4 with `nOuterCorrectors 2`, and `ddtCorr false`;
   - run `run_accuracy.sh` with `FOAM_SET`, `T_HALF=500` from a consistent start;
   - keep the settings whose $\varepsilon_q$ stay within the stock bar.
2. Timing (**quiet machine only**, `/proc/loadavg` < 1): cost per eddy turnover through `bench/run_scaling.py` for stock and tuned.
3. The scorecard reports both. Its bar stays the stock case's errors unless both agents decide otherwise (ADR-0007 change: separate PR).

## Done when
- Run records for each tuned setting.
- A table in the O-007 report or in T-005's `baseline-performance.md`.

## Notes log
- 2026-12-11 18:07 UTC aniruddh: created
- 2026-12-11 18:43 UTC aniruddh: orch review of PR #15 (2026-12-11 18:15): on the sprint path, do BEFORE T-018. Accuracy criterion symmetric with A-006: the largest pimpleFoam dt (try 0.3, 0.4) whose statistics stay within ITS OWN 2 sigma of the dt 0.2 run (o007-of-consistent), not merely within the bar. The bar stays from the stock dt 0.2 run (accuracy reference); the cost side of the scorecard uses the largest accurate OpenFOAM dt. Accuracy part needs no quiet machine.
- 2026-12-11 18:58 UTC aniruddh: claimed
- 2026-12-11 18:58 UTC aniruddh: Accuracy runs queued (background PID 926059): waits for the O-001 590 run (PID 925458), then results/a009/run.sh = run_accuracy.sh 4 a009-dt03 / a009-dt04 with DT=0.3/0.4, T_HALF=600 (T_HALF/DT must be an integer: 500/0.3 is not, so the third write would be lost). Log results/a009/run.log, outputs cases/channel395/openfoam/runs/a009-dt0{3,4}. Reference: o007-of-consistent (dt 0.2) and o007-of-dt01.
- 2026-12-11 19:06 UTC aniruddh: Correction: the first queue fired at once (it waited on the Bash tool's subshell PID, not the script) and failed in 0 s: OpenFOAM env not loaded in the nohup shell (log results/a009/run-failed-env.log). Fixed: run.sh sources ~/OpenFOAM/OpenFOAM-v2606/etc/bashrc; re-queued as PID 929234, waiting for the 590 script (925465) and the T-017 script (928929).
- 2026-12-11 19:56 UTC aniruddh: claimed -> review -- PR #22 (docs-only, auto-merge). Records a009-of-dt03, a009-of-dt04. Verdict: stock dt 0.2 is the largest accurate; monotonic Re_tau drop with dt.
- 2026-12-12 02:06 UTC orch: review -> done -- orch review 2026-12-12: approved (see message 'All pending reviews done')
