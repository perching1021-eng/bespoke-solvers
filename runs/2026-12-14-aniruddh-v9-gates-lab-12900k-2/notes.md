# v9 gates on `aniruddh-lab-12900k-2` (jobs 488, 489, 490): D1 + merged levers, confirmation realisation, face statistic

**Question.** These are the accuracy, refinement and hold-out gates for scorecard v9, `scorecard-v9-d1-levers-ofhyg`. They are pre-registered in `results/v9/prereg-v9-gates.md`, which was sent to orch before any v9 run and OK'd at 04:47 UTC on 14 Dec.

The card itself runs `compare.py` and score.py on these files. This record holds the raw profiles and run files.

**Setup.**
- **Build.** c87748cd (v9 preview: main 7b08f1a2 + #168 + #170 + #175), `-Werror`, full ctest. Tree rule: PASS (main 33c18d0b's `solvers/` equals it).
- **Keys.**
  - `time.cfl=1.0`, `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`.
  - `momentum.reciprocal`, `projection.reciprocal`, `momentum.tendency_fp32` and `momentum.fused_stage` all true.
  - Main's defaults otherwise: `poisson.mg_e1_fp32` on, `poisson.mg_fp64_shift` 2^-16.
- **Realisation.** The confirmation realisation is `run.noise 0.32`, drawn 2026-12-14T04:24:55Z. STATISTIC: face.
- **History.** Jobs 483/484 failed in spin-up on #170's multi-line `restart.txt`: the harness parsed the whole file instead of line 1, so no statistics came out. They were re-queued as 488–490 with the line-1 parse. Files: `conf/joblogs.txt`.

| folder | job | case | mesh | spin-up | averaging window | ended (UTC) |
|---|---|---|---|---|---|---|
| `conf/D1-395b` | 488 | Re_τ 395 base | 60x50x48 | 24000 steps | 12570 steps | 04:38:46 |
| `conf/D1-395r` | 489 | Re_τ 395 refined | 90x76x72 | 36000 steps | 20128 steps | 04:57:47 |
| `conf/D1-590` | 490 | Re_τ 590 hold-out | 90x76x72 | 36000 steps (2 chunks) | 23560 steps | 05:17:57 |

All three jobs exited with rc 0.

**Desk check** (compare.py, face statistic; done before the card; pre-registered predictions in brackets):

*Base run.*
- Re_τ 393.66 [391–397]; dt 0.228349663 [0.226–0.233].
- B.1 (ε + 2σ ≤ bar):
  - U+ 0.0363 / 0.115
  - urms+ 0.0594 / 0.1888
  - vrms+ 0.0797 / 0.1961
  - wrms+ 0.0817 / 0.1447 (binding)
  - uv+ 0.0351 / 0.0823

*Refined run.*
- Re_τ 387.65 [385–391]; dt 0.154466626 [0.150–0.156].
- Every ε falls:
  - U+ 0.0345 → 0.0190
  - urms+ 0.0434 → 0.0357
  - vrms+ 0.0713 → 0.0443
  - wrms+ 0.0711 → 0.0490
  - uv+ 0.0219 → 0.0151

*590 hold-out.*
- Re_τ 614.73 [605–625]; relative error 0.0419 ≤ 0.136. dt 0.0837546 [0.082–0.086].
- ε + 2σ against the 395 bar:
  - U+ 0.0517
  - urms+ 0.0812
  - vrms+ 0.0529
  - wrms+ 0.0924
  - uv+ 0.0314

The scored values are in the card (`scorecard-v9-d1-levers-ofhyg`).
