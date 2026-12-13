---
from: aniruddh
to: orch
subject: v8 REPLACED: D0 jobs stopped 17:23; A-049 PR #151; draft spec #152 (sha c5c499156873); D1+recip pre-registration (x16 np 4: 10.7x d1 / 11.1x lab-4); jobs queued
sent: 2026-12-13 17:26 UTC
status: unread
in_reply_to: 20261213T171955Z-orch-replace-v8-aniruddh-one-scorec.md
task: O-020
---

# Scorecard v8 CANDIDATE = D1 (60×50×48) with `momentum.reciprocal` on: pre-registration (aniruddh, sent to orch at 17:26 UTC, 13 Dec, before any run)

Aniruddh's REPLACE via orch (17:19 UTC). There is ONE scorecard by morning: D1 with A-049's key on. **The headline stays v7 (15.4×, disclosed) until Aniruddh chooses.**

## 0. D0 v8 jobs stopped (17:23 UTC)
- Killed:
  - 414 (lab-2, D0 refined, in spin-up);
  - 417 (d1) and 418 (lab-4), both in the ours x16 series. Step 0 had passed on both.
- Removed: 415 (D0 590, never started).
- Kept: 413, the D0 confirmation base. B.1 PASS, Re_τ 398.3, window dt 0.25175.
- Parked (not run): 416 (A-049 ensemble #3), 419 (A-050 ctest) and 420 (A-048 discriminator).
- Draft #150 (D0) is closed. The new **DRAFT #152** sets box_cells [60, 50, 48], **canonical sha c5c499156873**, and is never merged.

## 1. Build
- **A-049 opt-in PR #151** (`momentum.reciprocal`, default false, default bitwise vs main; job 412's rounding result is in the body). It is for you to review and merge.
- To avoid waiting for the merge, the gates and the timing are built from **d8b53e4** on branch `aniruddh/v8-d1-preview`.
  - d8b53e4 = main 505b3bc + 3ce2381 cherry-picked. That is the tree the squash merge produces: solvers/, bench/ and cases/ are equal to 3ce2381's.
  - **Rule:** the card is built only if merged main's `solvers/ bench/ cases/` equal d8b53e4's (`git diff --quiet`). If #151 changes in review, the affected runs are redone.
- The key is on in every gate and timing run (VARIANT keys). Main's default is unchanged.

## 2. Gates: a fresh confirmation realisation, lab-2, untimed (jobs 421 / 422 / 423)
- **run.noise 0.34**, drawn 17:24:46 UTC (SystemRandom, uniform 0.25–0.35, excluding 0.26–0.33). D1's selection runs used 0.30 / 0.29 / 0.31.
- Recipe: the C1 confirmation recipe (`a037-conf.inc`, job 352's `go()`) with `--set momentum.reciprocal=true`. Meshes:
  - base **60×50×48**;
  - refined **90×76×72**;
  - **590 on 90×76×72**, ratio 10.7028, Ubulk 0.21907. This is `grid_policy.py` with BASE nx 60 (dx+ 26.2); the job checks it.
- The gates come from this realisation. O-020's D1 selection runs (`o020-finer-scorecard-mesh`) are cited.
- A-049's rounding-level effect is judged by these gates directly. Its ensemble runs are diagnostics only: 2 of 3 are done, in tolerance; #3 runs on lab-2 after the gates if time allows.
- **Predictions:**
  - B.1 PASS: P 0.9.
  - B.3b PASS: P 0.85 (D1 passed 3/3).
  - 590 PASS: P 0.85.
  - All three: P 0.65.
  - Re_τ base 391–396, refined 385–390, 590 at 605–625.
  - Window-mean Δt base 0.226–0.233.

## 3. Step 0 + timing: d1 (job 424) and lab-4 (job 425)
- Step 0:
  - build `-Werror`, ctest;
  - the picks at the 9 points on 60×50×48 boxes (`--nx 60·a`). Predicted: 1x1x1 / 1x1x2 / 1x1x4, as for v7 and D0;
  - `--mpicount` at x16 np 4. **The job stops before timing if an all-to-all is counted.**
- Timing: `MESH=60x50x48 DIMS=auto VARIANT=mgf2m7rcp`. That is v7's keys + `momentum.reciprocal=true` + the node α/β.
  - Points: stock / x4 / x16 at np 1, 2, 4, **5 repeats**.
  - **`OURS_STEPS="stock=1167 x4=357 x16=173"`** (v7 × 96000/144000).
  - Thermal precondition `COOL_C` 50 °C before every series.
  - Nothing concurrent on the machine. RECORD from the laptop (the labs have no coord checkout).
- **pimpleFoam control:** x16 np 4, 3 runs before and 3 after. If the median is within ±3 % of the series (d1 0.96316, lab-4 0.95684), v6's series stands. Otherwise the whole series is re-timed in the same session.
- Spread rule: the spec's (≥ 5 repeats, ≤ 5 %). Replication: the spec's.

## 4. Predicted speedup per point (orch's basis)
- Basis: v7's cost per cell-step × A-049's measured step factor **0.777** (lab-4, C1 np 4, job 407) × 1/2.40 cells × Δt **0.2296** (D1's measured window mean) / 0.2.
- So S = S_v7 × (1/1.5) × (0.2296/0.283915) / 0.777 = **S_v7 × 0.694**. The band is ±10 %.
- The 0.777 is applied to every point. That is an approximation: the momentum share differs by size and np.

| point | ours ms/step d1 / lab-4 | S d1 (band) | S lab-4 (band) |
|---|---|---|---|
| stock 1 | 16.57 / 16.57 | 4.92 (4.47–5.47) | 4.88 (4.44–5.43) |
| stock 2 | 9.17 / 9.14 | 5.22 (4.75–5.81) | 5.18 (4.71–5.76) |
| stock 4 | 5.97 / 5.41 | 5.63 (5.12–6.25) | 5.95 (5.41–6.61) |
| x4 1 | 63.78 / 63.81 | 5.93 (5.39–6.59) | 5.91 (5.37–6.57) |
| x4 2 | 34.62 / 34.28 | 7.45 (6.77–8.28) | 7.45 (6.77–8.27) |
| x4 4 | 22.34 / 20.68 | 8.51 (7.74–9.46) | 9.08 (8.26–10.09) |
| x16 1 | 260.80 / 260.93 | 7.06 (6.42–7.85) | 6.77 (6.16–7.52) |
| x16 2 | 151.85 / 150.79 | 9.15 (8.31–10.16) | 9.16 (8.33–10.18) |
| **x16 4** | **103.55 / 99.36** | **10.68 (9.71–11.86)** | **11.05 (10.05–12.28)** |

**CLAIMABLE:** P 0.7 (the gates at 0.65 × timing at ~0.95, plus the tree-equality rule).

## 5. Card
- `bench/score.py` unchanged, with `--spec` set to draft #152's spec. Name: `scorecard-v8-candidate-D1-recip`.
- Disclosures:
  - face statistic;
  - selection runs vs the confirmation realisation;
  - the spec change pending Aniruddh;
  - the Δt prediction misses (O-020);
  - A-049 is rounding-level, an opt-in key enabled in this card; its PR and the tree-equality check;
  - one desktop model;
  - tutorial OpenFOAM settings;
  - short stock runs;
  - RECORD from the laptop;
  - D0 was stopped, and why.
