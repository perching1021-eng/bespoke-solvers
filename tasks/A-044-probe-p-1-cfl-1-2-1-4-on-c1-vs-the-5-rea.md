---
id: A-044
title: Probe P-1: CFL 1.2 / 1.4 on C1 vs the 5-realisation CFL-1.0 ensemble (dt x1.2/x1.4; config only)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Card:** [cfl-limited-time-step](kb/techniques/cfl-limited-time-step.md); shortlist "Desktop levers" row 1 (O-013).

**Question:** is the time-step error at CFL 1.2 and at CFL 1.4 below C1's between-realisation spread? (Self-convergence, not a fit to the DNS.)

**Predicted:**
- Δt ratio 1.42 → ×1.2 (CFL 1.2) or ×1.4 (CFL 1.4) on the headline, with every phase unchanged per step.
- Survival probability: 0.5 at CFL 1.2, 0.2 at CFL 1.4.
- Expected shift at CFL 1.2: Re_τ −1 to −2, ε_U+ ≈ 0.004 (A-007 on stock: 0.006).

**One change:** `time.cfl` 1.2 or 1.4. Config only.

**Runs (untimed):**
- C1 base 40×50×48 only, on the v7 recipe (R2's keys and go(), main a674e2a).
- 3 realisations per CFL: run.noise 0.30 / 0.29 / 0.31.
- Machines: d1, lab-2, lab-4, one of each CFL per machine. About 3 min a run.
- After O-020's jobs, never displacing them.

**Reference:** the 5 CFL-1.0 base realisations R1–R5 (`c1-r4-r5-realisations`): face statistic, own u_τ.

**Kill criterion (pre-registered), per CFL.** The CFL is killed if any of the following holds:
- for any of U+, u'+, v'+, w'+, uv+, |mean ε(CFL) − mean ε(1.0)| > 2√(s²/3 + s²/5), with s = the sd of the 5 CFL-1.0 values;
- Re_τ fails the same test;
- B.1 fails in any run.

Otherwise it survives.

**Adopt:** nothing tonight. A survivor is a candidate for the next pre-registered scorecard, which reruns every gate including B.3b and the 590 at that CFL. No default change.

## Notes log
- 2026-12-13 15:14 UTC aniruddh: created
- 2026-12-13 15:16 UTC aniruddh: claimed
- 2026-12-13 15:16 UTC aniruddh: queued 15:17 UTC: d1 job 394, lab-2 395, lab-4 396 (results/p1cfl-n030/029/031 on each host; ~6 min each); labs were idle and O-020 not yet approved (O-020 waits at most a few minutes)
- 2026-12-13 15:21 UTC aniruddh: claimed -> done -- KILLED both (a044-p1-cfl-probe): CFL 1.2 U+ -0.0037/0.0033, Re_tau -1.51/1.50; CFL 1.4 U+, v'+, uv+, Re_tau
