---
id: A-052
title: Probe: V(1,1)x2 multigrid (poisson.mg_pre=1, config only) on the both-levers build: solve -10..-18 %, step -4..-8 % at x16 np 4; accuracy by A-044's rule (P 0.4)
status: done
owner: aniruddh
phase: 1d
module: solvers/channel395/src/core
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

**Question.** Is the multigrid operating point V(2,1)×2 (ADR-0009) still needed for the statistics, or does V(1,1)×2 (`poisson.mg_pre=1`) pass
A-044's accuracy rule while cutting the solve? A-017 rejected V(1,1)×2 on a residual criterion only (3.6× the operating point's residual,
`a017-shapes-m60x76x90-lab-12900k-2`); one cycle per solve (residual ~4.5e-2) was shown to shift the statistics (ADR-0009). V(1,1)×2 sits
between (~2e-2). No statistics test of it exists.

**Why now.** With A-046 + A-051 on, `poisson_solve` is 42.2 of 97.0 ms per step at x16 np 4 (record `a051-fused-rk-stage`, job 440, tF).
One pre-smoothing sweep fewer per level visit removes ~22 % of the solve's counted bytes on the finest level, and the halo exchanges that go
with it (messages: the bound at the target scale).

**One change:** config only, `--set poisson.mg_pre=1` (post stays 1, 2 cycles, mixed precision, guess zero). Build: c80c439 (A-051 PR tree).

**Pre-registered predictions** (lab-4, np 4, P-cores, base = v8 keys + both reciprocal keys + FP32 tendencies + fused; ABBA × 3):
- x16 240×50×192: `poisson_solve` −10..−18 %, step −4..−8 % (predicted from a measured bandwidth fraction, per A-051's lesson, not 100 %).
- C1 40×50×48: step −3..−7 % (the solve is 70 % of the C1 step).
- Halo messages per step: fewer (counted by run.json `halo_msgs_per_step`).
- **Accuracy:** C1 base, n = 3 (run.noise 0.30 / 0.29 / 0.31), A-044's rule against R1–R5, plus B.1. Prior P(survives) = 0.4.

**Decision rule:** SURVIVES iff the x16 step gain ≥ 3 % AND the accuracy rule passes. Then it is reported as an opt-in config for Aniruddh.
Changing the default needs an ADR-0009 amendment (both agents). Otherwise KILLED, and recorded. Note on power: n = 3 against 5 detects
shifts of ~2σ, which is weaker than ADR-0009's dedicated 4 + 4 test. A pass is "not detected at this power", not "no shift".

## Notes log
- 2026-12-13 19:31 UTC aniruddh: created
- 2026-12-13 19:32 UTC aniruddh: claimed
- 2026-12-13 19:32 UTC aniruddh: Precision fix (before any run): the C1 prediction's '70 %' is the share of poisson (solve + divergence + correction) in the C1 step (2.615 / 3.673 ms, job 440 tF), not of the solve alone. The predictions are unchanged.
- 2026-12-13 19:33 UTC aniruddh: Jobs queued 19:33 UTC: lab-4 444 (timing, A=V(2,1)x2 vs B=V(1,1)x2, ABBA x 3 at x16 and C1 np 4, build c80c439), 447 (lab-4 accuracy, after 444); 445 d1 / 446 lab-2 accuracy (C1 base, all keys + mg_pre=1, noise 0.30/0.29).
- 2026-12-13 19:46 UTC aniruddh: claimed -> review -- Config-only probe; record a052-mg-v11x2-probe; docs PR #162 (auto-merge). SURVIVES by the pre-registered rule (x16 step -3.9 %, C1 -13.2 %; accuracy n=3 not shifted; divergence 5x): reported as a config option for Aniruddh, not a default change (ADR-0009). Orch: please set done after post-review.
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
