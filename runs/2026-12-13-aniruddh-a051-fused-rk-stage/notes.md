# A-051: fused RK stage (`momentum.fused_stage`, opt-in). **SURVIVES** (adopt opt-in): x16 np 4 step **−9.0 %** (FP64) / **−5.3 %** (FP32 tendencies), FP64 bitwise, accuracy n = 3 SURVIVES; every x16 prediction **missed on the slow side**

**Question.** With A-049's key the momentum kernels are DRAM-bound out of cache (record `a046-momentum-roofline`), so the precondition of the
card `fused-rk-stage-kernel` (rejected on 12 Dec, when A-005 found the kernel compute-bound) now holds. Does one sweep per RK stage over
$k$ planes speed up the step where the kernel is bandwidth-bound, and do the results stay the same?

**Change** (branch `aniruddh/A-051-fused-rk-stage` c80c439 = A-046's PR branch 9861106 + 1 commit). `rhsT` writes each row through a sink
(`rowAt(c, j, k)`, `planeDone(k)`); the default sink is the tendency array (main's rhs). `fusedStage()` gives it a 2-plane FP64 buffer and,
once plane $k$ is complete, runs the RK update of plane $k-1$: nothing reads its old velocity any more (the stencil reaches $k \pm 1$, and the
$z$ ghosts are copies made before the stage). The update reads $R^{old}$ and writes $R^{new}$ into the same array (no $R^{new}$ array, no
swap). Compulsory bytes per cell-stage, counted from the code: FP64 184 → 112 (−39 %), with FP32 tendencies 136 → 88 (−35 %).

**Pre-registered** (task A-051, before job 440 was queued): x16 np 4 with FP32 tendencies `momentum` −25..−35 %, step −7..−10 %; x16 FP64
`momentum` −30..−39 %, step −10..−14 %; C1 np 4 step within ±3 %; FP64 `restart.bin` fused == unfused bitwise (with and without
`projection.reciprocal`). Accuracy for fused + FP32 tendencies n = 3 by A-044's rule. Adopt opt-in iff the x16 np 4 step gain is ≥ 3 % over
the unfused counterpart AND (bitwise OR accuracy survives).

## Step 0 (lab-4 job 440): PASS
- Build `-Werror` (branch and main 01e86a9); ctest **12/12**. New `test_m3 decomp ... fused` runs vs the default 1-rank run: 1 rank
  **0.00** (bitwise); 4 ranks LES + both reciprocal keys 1.08e-15; multigrid 2×1×2 + `momentum.reciprocal` 5.31e-15 (the layouts' usual
  round-off); FP32 tendencies on 1×1×4 (4 ranks along $z$) 5.38e-10, inside the tf32 window (max |U| 0.22).
- `restart.bin` after 40 steps (C1 np 4): branch default vs main **IDENTICAL**; fused vs unfused with v7 keys (FP64) **IDENTICAL**; fused vs
  unfused with both reciprocal keys (FP64) **IDENTICAL**: the prediction holds, the fused stage is bitwise the unfused one in FP64. With FP32
  tendencies they differ (1 518 673 of 3 072 000 bytes; the same order as FP32 tendencies vs FP64, 1 504 761), as expected: the current
  stage's $R$ enters unrounded.

## Timing (lab-4 job 440)
lab-4 (`aniruddh-lab-12900k-4`), job 440, timing 19:08–19:23 UTC, load 0.77 at start (the job waits for < 1.0). np 4 on P-cores 0–3, OMP 1,
from laminar; process grid 1×1×4 in all 48 runs. b = v8 keys (multigrid, 2 fixed V(2,1) cycles, mixed precision, CFL 1.0) + both reciprocal
keys; bF = b + `momentum.fused_stage`; t = b + `momentum.tendency_fp32`; tF = t + fused. Order b bF t tF tF t bF b × 3 per size; x16 = 240×50×192
($L_x$ 16, $L_z$ 8; `run.dims auto`, v8's node α/β), 300 steps after 5 warm-up; C1 = 40×50×48, 1505 after 5. `timing.py` (medians of 6; ms per step):

| size | variant | n | step ms (median) | step-io ms (median) | momentum ms (median) | poisson ms (median) | halo ms (median) | sgs ms (median) | step range, spread |
|---|---|---|---|---|---|---|---|---|---|
| x16 | b | 6 | 112.705 | 112.300 | 39.872 | 60.406 | 2.834 | 4.147 | 112.480–113.298, 0.7 % |
| x16 | bF | 6 | 102.528 | 102.120 | 28.745 | 61.287 | 2.848 | 4.150 | 102.292–102.780, 0.5 % |
| x16 | t | 6 | 102.493 | 102.078 | 29.350 | 60.588 | 2.853 | 4.140 | 101.989–102.773, 0.8 % |
| x16 | tF | 6 | 97.035 | 96.625 | 23.204 | 61.342 | 2.849 | 4.144 | 96.907–97.354, 0.5 % |
| c1 | b | 6 | 3.651 | 3.630 | 0.562 | 2.606 | 0.183 | 0.185 | 3.600–3.741, 3.9 % |
| c1 | bF | 6 | 3.678 | 3.655 | 0.604 | 2.590 | 0.183 | 0.184 | 3.611–3.757, 4.0 % |
| c1 | t | 6 | 3.630 | 3.627 | 0.569 | 2.592 | 0.182 | 0.184 | 3.534–3.654, 3.3 % |
| c1 | tF | 6 | 3.673 | 3.661 | 0.588 | 2.615 | 0.182 | 0.185 | 3.595–3.778, 5.0 % |

x16: bF/b step 0.9097 (-9.0 %), step-io 0.9094, momentum 0.7209 (-27.9 %), poisson 1.0146; step ranges separate
x16: tF/t step 0.9468 (-5.3 %), step-io 0.9466, momentum 0.7906 (-20.9 %), poisson 1.0124; step ranges separate
x16: t/b step 0.9094 (-9.1 %), step-io 0.9090, momentum 0.7361 (-26.4 %), poisson 1.0030; step ranges separate
x16: tF/b step 0.8610 (-13.9 %), step-io 0.8604, momentum 0.5820 (-41.8 %), poisson 1.0155; step ranges separate
c1: bF/b step 1.0075 (+0.8 %), step-io 1.0067, momentum 1.0757 (+7.6 %), poisson 0.9938; step ranges OVERLAP
c1: tF/t step 1.0118 (+1.2 %), step-io 1.0094, momentum 1.0338 (+3.4 %), poisson 1.0085; step ranges OVERLAP
c1: t/b step 0.9944 (-0.6 %), step-io 0.9992, momentum 1.0119 (+1.2 %), poisson 0.9948; step ranges OVERLAP
c1: tF/b step 1.0062 (+0.6 %), step-io 1.0085, momentum 1.0462 (+4.6 %), poisson 1.0033; step ranges OVERLAP

**Against the pre-registration (x16 np 4; all step ranges separate):**

| pair | step | pre-registered | `momentum` | pre-registered |
|---|---|---|---|---|
| FP64, unfused → fused (b → bF) | **−9.0 %** | −10..−14 % (**miss**, slow side) | −27.9 % | −30..−39 % (**miss**) |
| FP32 tendencies, unfused → fused (t → tF) | **−5.3 %** | −7..−10 % (**miss**, slow side) | −20.9 % | −25..−35 % (**miss**) |
| both levers (b → tF) | −13.9 % | n/a | −41.8 % | n/a |

- C1 np 4 (in cache): bF/b +0.8 %, tF/t +1.2 %, inside ±3 % (ranges overlap). `momentum` itself is 3–8 % slower there: the buffer and
  the later update of each plane cost a little when nothing is saved on bytes.
- t/b reproduces A-046 slice 2 in an independent job: step −9.1 %, `momentum` −26.4 % (job 436: −9.0 % / −26.3 %).
- **Why the miss.** The bands assumed time ∝ counted bytes, i.e. the same bandwidth use before and after. Implied traffic at the counted
  bytes (576 000 cells per rank, 4 ranks, lab-4 triad 32.9 GB/s):

  | variant | B per cell-stage | core-ns per cell-stage | implied GB/s | of triad |
  |---|---|---|---|---|
  | b | 184 | 23.07 | 31.9 | 97 % |
  | bF | 112 | 16.63 | 26.9 | 82 % |
  | t | 136 | 16.98 | 32.0 | 97 % |
  | tF | 88 | 13.43 | 26.2 | 80 % |

  The unfused kernels stream at ~97 % of triad; the fused ones at 80–82 %, so time fell less than the bytes. This job does not separate
  uncounted traffic (e.g. neighbour planes re-read from beyond L2) from a kernel nearing its other limits (in cache, tF costs 8.2 core-ns).
  Lesson for the next byte lever here: predict from a measured bandwidth fraction, not from 100 %.

## Accuracy (jobs 441 d1 / 442 lab-2 / 443 lab-4)
C1 base 40×50×48, both reciprocal keys + FP32 tendencies + fused (the FP64 fused path is bitwise the unfused one and needs no run),
branch c80c439, run.noise 0.30 (d1, job 441) / 0.29 (lab-2, 442) / 0.31 (lab-4, 443), v7 recipe (`a051acc.inc` = `a046acc.inc` with the key
added), untimed, 19:06–19:26 UTC. `eval_a049.py results/a051/acc a051 tffu` (`eval-n3.txt`): compare.py face statistic against pimpleFoam
o007, B.1 via `bench/score.py`, A-044's rule against the R1–R5 CFL-1.0 ensemble.

| q | ensemble mean (n = 5) | fused + FP32 tendencies (n = 3) | shift / tolerance | per run (n030 / n029 / n031) |
|---|---|---|---|---|
| $U^+$ ε | 0.0532 | 0.0534 | +0.0002 / 0.0033 | 0.0524 / 0.0512 / 0.0567 |
| $u'^+$ ε | 0.0582 | 0.0577 | −0.0006 / 0.0037 | 0.0554 / 0.0578 / 0.0599 |
| $v'^+$ ε | 0.0726 | 0.0704 | −0.0022 / 0.0081 | 0.0728 / 0.0701 / 0.0683 |
| $w'^+$ ε | 0.0802 | 0.0830 | +0.0028 / 0.0111 | 0.0820 / 0.0850 / 0.0821 |
| $uv^+$ ε | 0.0218 | 0.0217 | −0.0001 / 0.0013 | 0.0228 / 0.0198 / 0.0224 |
| $\mathrm{Re}_\tau$ | 400.77 | 400.89 | +0.12 / 1.50 | 400.52 / 399.95 / 402.20 |

B.1 PASS in all three; window-mean Δt 0.2844 / 0.2878 / 0.2811. **SURVIVES**: every shift is inside its tolerance (largest relative:
$v'^+$ and $w'^+$, 27 % and 25 %).

## Verdict
Pre-registered rule: adopt opt-in iff the x16 np 4 step gain over the unfused counterpart is ≥ 3 % AND (bitwise OR accuracy survives).
FP64: −9.0 % and bitwise; FP32 tendencies: −5.3 % and accuracy survives. **Adopt as opt-in** (PR from `aniruddh/A-051-fused-rk-stage-pr`;
orch reviews). The predictions missed on the slow side and are reported as misses. Not in any card; the default is Aniruddh's choice.
- **Where it applies:** where the momentum kernels run out of cache, as the target's weak-scaling blocks do (v8c: 1.64 M cells per
  rank). In cache it costs ~1 % of a step.
- **Not a claim:** a component timing on one machine. A speedup is quoted only from a CLAIMABLE scorecard.
