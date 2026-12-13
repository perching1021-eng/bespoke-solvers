---
id: A-045
title: Experiment: skip stage 2's projection (time.pressure_stages=13, opt-in): step -18 % predicted, splitting error ~0.2 of O-016's
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/case
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** [skip-stage-projection](kb/techniques/skip-stage-projection.md); shortlist "Desktop levers" row 2 (O-013).

**Predicted:**
- `poisson` is 55 % of a v7 step (`a036-v7perf-lab-12900k-4`). Two projections instead of three gives step −18 %, i.e. ×1.22, if accuracy holds.
- Splitting error ≈ 0.2 of O-016's `last` (ε_U+ ≈ −0.004 at CFL 1).
- Probability 0.4.

**One change:** an opt-in stage mask, `time.pressure_stages=13`, using O-016's mechanism:
- stage 2 applies the latest pressure's gradient explicitly;
- stage 3 projects with (α2 + α3)Δt.
- The default `all` stays bitwise. Evidence: restart.bin identical with the key absent, and ctest.

**Measure:**
- Timers `poisson` and `step` (np 4, ABBA × 3 on an idle lab machine).
- Accuracy: C1, 3 realisations against the 5-realisation `all` ensemble. Same kill rule as the CFL probe.

**Adopt / reject:**
- Adopt as an option if no gate quantity shifts beyond the ensemble rule and the step falls by at least 12 %.
- Otherwise reject, recording the measured shift next to the prediction.

## Notes log
- 2026-12-13 15:15 UTC aniruddh: created
- 2026-12-13 15:43 UTC aniruddh: claimed
- 2026-12-13 15:44 UTC aniruddh: branch aniruddh/A-045-skip-stage-projection b61af7b. Queued 15:5x UTC: lab-4 job 397 (build, ctest, default vs main bitwise, ABBA x3 timing all vs 13 on C1 np 4), then 400; accuracy C1 base ps13 realisations: d1 398 (noise 0.30), lab-2 399 (0.29), lab-4 400 (0.31); judged by the pre-registered ensemble rule (as A-044) vs R1-R5
- 2026-12-13 15:51 UTC aniruddh: claimed -> done -- REJECTED per pre-registration: step -18.2 % (pred -18 %) but U+, uv+, Re_tau shift beyond the ensemble (Re_tau -5.2, tol 1.5); record a045-skip-stage-projection; branch kept unmerged
