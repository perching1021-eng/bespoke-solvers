# A-042 fused global reductions: mpicount, equivalence and the C1 accuracy gates

Branch `aniruddh/A-042-fused-reductions`, solver sources at c6def95. ce2d247 changes only tests and README.
The key is `poisson.reductions_fused` (default false). The flow-rate bulk sum rides on the multigrid solve's last all-reduce
(`sumAlso`), and the deferred mean shift removes the separate mean all-reduce.

## 1. Messages (measured with mpicount; lab-2 job 376, x16, np 8, auto 2x1x4)
Per rank per step (mean), fused vs separate:

| call | fused | separate |
|---|---|---|
| Allreduce calls | 4.00 | 7.00 |
| everything else (Isend/Irecv/Waitall/Gather/Scatter) | identical | identical |

run.json reports allreduces_per_step 4.14 vs 7.14; the step-0 set-up is included.
test_mg 3h: phi is bitwise and the sums are bitwise; 2 fewer all-reduces per solve on 1, 2 and 7 ranks.

## 2. Equivalence (lab-2 job 376c; restart_test over 12 steps, fused vs separate)
- FP64 multigrid: max |diff| 2.1e-15 (np 1), 7.5e-16 (np 4), 5.3e-16 (np 4, mg-last).
- Mixed precision (the default): 6.0e-12 to 2.4e-11. The FP32 sweeps flip roundings once the bulk's summation order changes.

So the change is the same algorithm up to rounding. restart_test's `reductions-fused` block now runs with
`poisson.mg_precision=double`, keeping its 1e-12 bound (DECISION logged 2026-12-13).

## 3. Accuracy gates: the v7 recipe (a037-conf.inc), paired with R2
Runs use the R2 recipe with `poisson.reductions_fused=true`: run.noise 0.29, the same keys, the same spin-up chunking and a 3200-unit window.
The window's step count follows the dt at the end of spin-up.
- C1-395b ran on d1 (job 378), C1-395r on lab-2 (job 377), C1-590 on lab-4 (job 379). All runs are untimed.
- Each run's config differs from R2's only in run.init (its own spin-up), io.grid (a path, with the same md5 recipe), time.steps and io.save_every (the dt-derived window), and `poisson.reductions_fused`.
- Eval: `eval_a037.py` from record a036-c1-confirmation-noise029, unchanged. Output is in `eval/`.

| statistic | accuracy (B.1) | 590 hold-out | refinement (B.3b) |
|---|---|---|---|
| C1-face (judging) | PASS | PASS | **FAIL**: (a) urms+ +0.0148 > k*s_comb 0.0121 |
| C1-centre | PASS | PASS | **FAIL**: (a) urms+ +0.0258 > 0.0128 |

The refined run passes the bar itself on every quantity in both statistics, so B.3b(b) is PASS.

### Three independent C1 realisations, B.3b(a): change = eps_ref - eps_base / k*s_comb
A rounding-level change decorrelates the turbulent trajectory within a few eddy turnovers. R3 is therefore a third
realisation of the same physics, not a different scheme.
### C1-face: B.3b(a) change = eps_ref - eps_base vs k*s_comb

| q | R1 | R2 | R3 |
|---|---|---|---|
| U+ | -0.0074 / 0.0057 PASS | -0.0070 / 0.0063 PASS | -0.0063 / 0.0027 PASS |
| urms+ | +0.0162 / 0.0166 PASS | +0.0128 / 0.0522 PASS | +0.0148 / 0.0121 FAIL |
| vrms+ | -0.0359 / 0.0205 PASS | -0.0233 / 0.0334 PASS | -0.0372 / 0.0119 PASS |
| wrms+ | -0.0134 / 0.0237 PASS | -0.0135 / 0.0390 PASS | -0.0252 / 0.0138 PASS |
| uv+ | -0.0062 / 0.0230 PASS | -0.0042 / 0.0278 PASS | -0.0057 / 0.0144 PASS |

### C1-centre: B.3b(a) change = eps_ref - eps_base vs k*s_comb

| q | R1 | R2 | R3 |
|---|---|---|---|
| U+ | -0.0074 / 0.0057 PASS | -0.0070 / 0.0063 PASS | -0.0063 / 0.0027 PASS |
| urms+ | +0.0217 / 0.0175 FAIL | +0.0271 / 0.0548 PASS | +0.0258 / 0.0128 FAIL |
| vrms+ | -0.0471 / 0.0207 PASS | -0.0318 / 0.0327 PASS | -0.0490 / 0.0117 PASS |
| wrms+ | -0.0269 / 0.0232 PASS | -0.0253 / 0.0382 PASS | -0.0372 / 0.0139 PASS |
| uv+ | -0.0062 / 0.0230 PASS | -0.0042 / 0.0278 PASS | -0.0057 / 0.0144 PASS |

## Reading
- urms+ gets worse under refinement in every realisation.
  - Face: +0.0162, +0.0128, +0.0148.
  - Centre: +0.0217, +0.0271, +0.0258.
  - R3's changes lie inside the R1 to R2 spread on every quantity.
- The verdict flips with k*s_comb. That comes from the half-window sigma, a one-split estimate.
  - The base urms+ sigma (face) is 0.0062 (R1), 0.0235 (R2) and 0.0053 (R3).
  - R2 passed with an unusually large sigma. R1 passed face by 0.0004 and failed centre.
- Face statistic tally: 2 of 3 realisations pass B.3b. Centre: 1 of 3.
- This says nothing for or against A-042 itself. Section 2 already establishes it as rounding-level.
- It does say that C1's B.3b(a) pass on urms+ is marginal. v7 calls the scorecard mesh "passes every gate ... on two independent realisations".
- The gate is not changed here (ADR-0007). Whether C1 stays the scorecard mesh is for orch to decide. It is reported to orch with this record.

## Files
- `C1-395b/`, `C1-395r/`, `C1-590/`: profiles (full and h1/h2), run.json, restart.txt and log.txt for the window runs. No restart.bin.
- `eval/`: cards and summary.
- `logs/`: jobs 376, 376c, 377, 378, 379 (redacted).
- `scripts/`: a042-acc.inc and the job scripts.
