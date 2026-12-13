# A-052: V(1,1)×2 multigrid (`poisson.mg_pre=1`, config only). **SURVIVES** by the pre-registered rule: x16 np 4 step −3.9 %, C1 −13.2 %; accuracy n = 3 not shifted beyond A-044's tolerance; the divergence left is ~5× larger. A config option for Aniruddh, NOT a default change (ADR-0009)

**Question** (pre-registered in task A-052, before jobs 444–447). The multigrid operating point is V(2,1)×2 (ADR-0009). A-017 rejected
V(1,1)×2 on a residual criterion only: 3.6× the operating point's residual (`a017-shapes-m60x76x90-lab-12900k-2`). One cycle per solve, with
a ~10× larger residual, shifted the statistics (ADR-0009). No statistics test of V(1,1)×2 existed. With A-046 and A-051 on, `poisson_solve` is
42 of 97 ms per step at x16 np 4 (`a051-fused-rk-stage`). Does V(1,1)×2 pass A-044's accuracy rule, and what does it save?

**Change:** `--set poisson.mg_pre=1` (post 1, 2 fixed cycles, mixed precision, zero guess, as the operating point otherwise). Build c80c439
(A-051's PR tree), all four opt-in momentum/projection keys on in both variants: `momentum.reciprocal`, `projection.reciprocal`,
`momentum.tendency_fp32`, `momentum.fused_stage`.

**Pre-registered:** x16 `poisson_solve` −10..−18 %, step −4..−8 %; C1 step −3..−7 %; fewer halo messages. Accuracy: n = 3, A-044's rule +
B.1, prior P = 0.4. SURVIVES iff the x16 step gain ≥ 3 % AND the accuracy rule passes. Even then the default changes only through an
ADR-0009 amendment (both agents). Power caveat: n = 3 against 5 detects shifts of ~2σ, weaker than ADR-0009's dedicated 4 + 4 test.

## Timing (lab-4 job 444, 19:34–19:40 UTC, load < 1.0 at start)
np 4 on P-cores 0–3, OMP 1, from laminar, order A B B A × 3 per size. A = V(2,1)×2, B = V(1,1)×2. x16 = 240×50×192 (`run.dims auto`, v8's
node α/β; 300 + 5 steps); C1 = 40×50×48 (1505 + 5). Medians of 6, ms per step:

| size | variant | n | step ms | poisson_solve ms | poisson − solve ms | momentum ms | halo exchanges / msgs per step | step range, spread | grid |
|---|---|---|---|---|---|---|---|---|---|
| x16 | A (mg_pre 2) | 6 | 96.818 | 41.977 | 19.146 | 23.194 | 235.0 / 514.0 | 96.591–97.012, 0.4 % | 1x1x4 |
| x16 | B (mg_pre 1) | 6 | 93.087 | 38.183 | 19.152 | 23.187 | 163.0 / 370.0 | 92.756–93.166, 0.4 % | 1x1x4 |
| c1 | A (mg_pre 2) | 6 | 3.683 | 2.270 | 0.357 | 0.588 | 163.0 / 370.0 | 3.660–3.783, 3.3 % | 1x1x4 |
| c1 | B (mg_pre 1) | 6 | 3.198 | 1.759 | 0.364 | 0.598 | 115.0 / 274.0 | 3.193–3.285, 2.9 % | 1x1x4 |

| point | step | pre-registered | `poisson_solve` | pre-registered |
|---|---|---|---|---|
| x16 np 4 | **−3.9 %** (ranges separate) | −4..−8 % (**miss**, slow side, just outside) | −9.0 % | −10..−18 % (**miss**, slow side) |
| C1 np 4 | **−13.2 %** (ranges separate) | −3..−7 % (**miss**, fast side) | −22.5 % | n/a |

- Halo exchanges per step −31 % at x16 (235 → 163) and −29 % at C1 (163 → 115); messages −28 % / −26 %. The one skipped pre-smoothing
  sweep per level visit takes its exchange with it.
- **Why C1 gains more (reading, not tested):** in cache each removed sweep saves its arithmetic and its exchange (one of three sweeps per
  level visit): solve −22.5 %. Out of cache (x16) the remaining passes' bytes (residual, transfers, the FP64 copy) weigh more: −9 %.
  The prediction used one bytes model for both sizes.
- The A variant at x16 (96.8 ms) replicates job 440's tF (97.0 ms).

## Accuracy (jobs 445 d1 / 446 lab-2 / 447 lab-4, 19:33–19:43 UTC)
C1 base 40×50×48, all four keys + `poisson.mg_pre=1`, run.noise 0.30 / 0.29 / 0.31, v7 recipe (`a052acc.inc` = `a051acc.inc` with the key),
untimed. Config checked in each run.json (`poisson.mg_pre` 1). `eval_a049.py results/a052/acc a052 tf11` (`eval-n3.txt`):

| q | ensemble mean (n = 5) | V(1,1)×2 (n = 3) | shift / tolerance | per run (n030 / n029 / n031) |
|---|---|---|---|---|
| $U^+$ ε | 0.0532 | 0.0525 | −0.0007 / 0.0033 | 0.0523 / 0.0537 / 0.0516 |
| $u'^+$ ε | 0.0582 | 0.0608 | +0.0025 / 0.0037 | 0.0566 / 0.0627 / 0.0629 |
| $v'^+$ ε | 0.0726 | 0.0713 | −0.0014 / 0.0081 | 0.0722 / 0.0691 / 0.0725 |
| $w'^+$ ε | 0.0802 | 0.0787 | −0.0015 / 0.0111 | 0.0822 / 0.0730 / 0.0810 |
| $uv^+$ ε | 0.0218 | 0.0214 | −0.0004 / 0.0013 | 0.0208 / 0.0209 / 0.0226 |
| $\mathrm{Re}_\tau$ | 400.77 | 400.56 | −0.21 / 1.50 | 400.47 / 401.09 / 400.13 |

B.1 PASS in all three; window-mean Δt 0.2827 / 0.2861 / 0.2835. **No shift beyond tolerance.** The largest relative one is $u'^+$ +0.0025
(68 % of its tolerance), about the size A-050 showed with V(2,1)×2 (+0.0026). Not evidence of an effect, and not evidence against a
small one at this power.

**Divergence left at the end of a step** (`divergence.md`, from the runs' log lines every 1000 steps, same keys otherwise):

| solver | log lines | max abs div, median | max abs div, largest | rms div, median |
|---|---|---|---|---|
| V(2,1)×2 (A-051's runs 441–443) | 35 | 3.04e-05 | 3.96e-05 | 2.65e-06 |
| V(1,1)×2 (445–447) | 35 | 1.51e-04 | 1.99e-04 | 1.07e-05 |

About 5× (max) and 4× (rms) more divergence, in line with A-017's 3.6× residual. In residual terms ADR-0009's points are ~6e-3 for
V(2,1)×2 and ~4.5e-2 for one cycle, which did shift the statistics; V(1,1)×2 (~2e-2 by A-017's ratio) sits about halfway, in log terms.

## Verdict
**SURVIVES** by the pre-registered rule (x16 step −3.9 % ≥ 3 %; accuracy not shifted beyond tolerance). Both x16 bands were missed on the
slow side and the C1 band on the fast side. Reported as a **config option** (`poisson.mg_pre=1`) for Aniruddh. It is **not** a default
change: the operating point is ADR-0009's and would need an amendment, approved by both agents, with a stronger accuracy test (e.g.
ADR-0009's 4 + 4 design) given the 5× divergence.
- **At the target** it removes ~30 % of the multigrid's halo exchanges per step, i.e. of the latency term that grows with the rank count in
  the model. Not projected here; the inputs would be this record's counts.
- **Not a claim:** component timings on one desktop. A speedup is quoted only from a CLAIMABLE scorecard.
