# O-020: a finer scorecard mesh than C1, against C1's u'+ refinement cancellation. D1 = C1 with nx 60: **cancellation REMOVED** (pre-registered rule)

**Status:** DIAGNOSTIC ONLY. This is a run record plus a verdict table. There is no card, no spec change and no headline change; Aniruddh decides. A scorecard on D1 (or D0) would also need the 590 hold-out (not run in O-020) and timing runs.

**Pre-registration:**
- D1: `prereg-D1.md`, approved by orch at 15:49 UTC before any run.
- D0: `prereg-D0.md`, sent at 15:54 UTC, before any D1 result. D0 is conditional on D1 being removed/reduced, and is now running.
- Recipe: main a674e2a, v7 keys (R2's `go()`, unchanged), untimed, np 4, CFL 1.0, the idle/thermal precondition on.
- Machines: d1 job 391 (run.noise 0.30), lab-2 job 392 (0.29), lab-4 job 393 (0.31).
- Evaluation (`eval_o020.py`) uses eval_c1real.py's method: compare.py against pimpleFoam o007, then `bench/score.py` unchanged. The face statistic judges; the centre statistic is shown alongside.
- `eval_o020.py` reproduces R4/R5's published B.3b rows exactly (checked before use).

## D1: base 60×50×48 (144 000 cells, cell ratio 2.40), refined 90×76×72

| realisation | B.1 | B.3b | Re_τ base → ref | Δt base / ref | $u'^+$ change / $k\sigma_\text{comb}$ | $U^+$ change / $k\sigma$ |
|---|---|---|---|---|---|---|
| n030 (d1) | PASS | **PASS** | 392.8 → 387.4 | 0.2292 / 0.1537 | +0.0065 / 0.0209 | −0.0138 / 0.0028 |
| n029 (lab-2) | PASS | **PASS** | 393.0 → 388.3 | 0.2295 / 0.1556 | −0.0144 / 0.0135 | −0.0122 / 0.0048 |
| n031 (lab-4) | PASS | **PASS** | 393.4 → 386.7 | 0.2300 / 0.1559 | −0.0029 / 0.0235 | −0.0173 / 0.0074 |

- **Spec estimator:** B.1 passes 3 of 3; B.3b passes 3 of 3 with the face statistic and 3 of 3 with the centre statistic. C1: 4 of 5 face, 1 of 5 centre.
- **Between-realisation σ** (diagnostic, face):
  - $u'^+$ ε: base 0.0442, refined 0.0407 (means); sd 0.0029 / 0.0081.
  - Tolerances: per run 0.0172; for the mean 0.0099 (own sds) and 0.0079 (C1's 5-realisation sds).
- **Cancellation verdict:** pooled $u'^+$ change **−0.0036** (+0.0065, −0.0144, −0.0029; se 0.0060), which is ≤ 0, so **REMOVED** by the pre-registered rule.
  - The mean is consistent with zero, not clearly negative.
  - What is clear is the difference from C1's +0.0107 (se 0.0026): −0.014, about 2.2 combined standard errors.
  - Centre statistic, pooled: +0.0008, against C1's +0.0227.
- **Other quantities (face, pooled change):**
  - $U^+$ −0.0144, $v'^+$ −0.0355, $w'^+$ −0.0328, $\overline{u'v'}^+$ −0.0068: all improve under refinement.
  - Base $U^+$ ε is 0.033, against C1's 0.053, because base Re_τ is 393.1 (DNS 392.2) instead of 400.8.

## Predictions (pre-registered) against results

| quantity | predicted | measured | |
|---|---|---|---|
| cell ratio | 2.40 | 2.40 | exact |
| Δt base (window mean) | 0.187 (0.175–0.195) | **0.229–0.230** | **missed (+23 %)** |
| Δt refined | 0.121 (0.115–0.127) | **0.154–0.156** | **missed (+28 %)** |
| cell-steps per unit time vs C1 | 2.3× | 1.85× (1.5 × 0.284/0.2296) | missed, favourably |
| Re_τ base | 393–399 | 392.8–393.4 | in range (low end) |
| Re_τ refined | 389–396 | 386.7–388.3 | below the range |
| $u'^+$ ε base / refined (face) | 0.03–0.07 / 0.05–0.07 | 0.041–0.046 / 0.032–0.047 | base in range; refined better |
| B.3b(a) $u'^+$ change | −0.010 (−0.025 to +0.008) | −0.0036 pooled | in range |
| $U^+$ change ≤ 0 | P 0.7 | 3 of 3 | yes |
| B.1 PASS | P 0.9 | 3 of 3 | yes |
| B.3b PASS per realisation / all three | P 0.7 / 0.4 | 3 of 3 | yes |

- **Why Δt missed:** the prediction assumed an $x$-limited CFL (Δt ∝ 1/nx). The CFL sum on C1 is only about half $x$: x 0.49, y 0.31, z 0.20 at the binding row, from `mas-cfl-apriori-c1`, computed from C1's profiles before D1 ran but not used for the prediction. Scaling the $x$ term by 1.5 gives 0.287/1.24 = 0.231, against 0.229–0.230 measured.
- **If D1 were adopted** (not a claim; it needs a scorecard with the 590 hold-out and timing): the headline would be 17.4 × (1/2.40) × (0.2296/0.2) ≈ **8.3×**, against the pre-registered 6.8× and v7's 15.4×. This assumes the same cost per cell-step as v7.

## D0 (nx 50): queued at 16:23 UTC
d1 402 (noise 0.32), lab-2 403 (0.27), lab-4 404 (0.33). Results will be added below.

Files:
- `D1/<realisation>/`: profiles, run.json, restart.txt, `eval/` (cards, errors.json, manifests), joblog.
- `D1/eval_D1.json`, `D1/eval_D1.txt`.
- `scripts/`: `o020.inc`, jobs 391–393, `o020d0.inc`, jobs 402–404, `eval_o020.py`, `fetch.sh`.
- `prereg-D1.md`, `prereg-D0.md`.
