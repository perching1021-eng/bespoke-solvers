# A-046 slice 2: FP32 RK tendencies (`momentum.tendency_fp32`, opt-in). **SURVIVES**: x16 np 4 step **−9.0 %** (`momentum` −26.3 %), C1 np 4 +1.1 % (no effect in cache); accuracy n = 3 **SURVIVES**

**Question.** With A-049's key the momentum kernels are DRAM-bound at x16 np 4 (record `a046-momentum-roofline`). If the RK tendencies
$R^{new}$, $R^{old}$ are stored in FP32 and the arithmetic stays FP64, does the step get faster where the kernel is bandwidth-bound,
and do the statistics stay within A-044's rule?

**Change** (branch `aniruddh/A-046-fp32-tendencies` 78a4d7d on A-050's ffcbfbe; PR branch `aniruddh/A-046-fp32-rk-tendencies` 9861106 =
main b5e631d + the same commit, `solvers/` tree identical): `FieldT<T>`; `rhsT<Recip, RT>` rounds once at the store; the RK update is one
generic lambda over either tendency pair. The tendencies are 48 of momentum's ~184 B per cell-stage (26 %).

**Pre-registered** (task A-046 note, before job 436 was queued): x16 np 4 `momentum` −20..−26 %, step −7..−9 %; C1 np 4 step within ±3 %
(in cache, no byte bound). Accuracy: 3 realisations, A-044's rule. Adopt opt-in iff x16 np 4 step gain ≥ 3 % AND accuracy survives.

## Step 0 (lab-4 job 436): PASS
- Build `-Werror` of the branch, A-050's ffcbfbe and main 6dbc5ce; ctest **12/12**.
- `test_m3 decomp ... tf32` vs the default 1-rank run (window $10^{-12}$ to $10^{-6}$ of $\max|U|$): 1 rank FFT 1.02e-9; 4 ranks LES with
  both reciprocal keys 8.58e-10; multigrid 2×1×2 with both keys 9.68e-10 (max |U| 0.22), i.e. ~4.5e-9 relative after 20 steps.
- `restart.bin` after 40 steps (C1 np 4, v7 keys): branch default vs main 6dbc5ce **IDENTICAL**; branch with both reciprocal keys vs
  ffcbfbe with both keys **IDENTICAL**. The default path is bitwise main.

## Timing (lab-4 job 436)
lab-4 (`aniruddh-lab-12900k-4`), job 436, timing 18:46–18:54 UTC, load 0.84 at start (the job waits for < 1.0). np 4 on P-cores 0–3,
OMP 1, from laminar. b = v8 keys (multigrid, 2 fixed V(2,1) cycles, mixed precision, CFL 1.0) + `momentum.reciprocal` + `projection.reciprocal`;
f = b + `momentum.tendency_fp32`. Order b f f b × 3 per size; x16 = 240×50×192 ($L_x$ 16, $L_z$ 8; `run.dims auto` with v8's node α/β,
grid 1×1×4 in all 12 runs), 300 steps after 5 warm-up; C1 = 40×50×48 (1×1×4), 1505 after 5. `timing.py` (medians of 6; ms per step):

| size | variant | n | step ms (median) | step-io ms (median) | momentum ms (median) | poisson ms (median) | halo ms (median) | sgs ms (median) | step range, spread |
|---|---|---|---|---|---|---|---|---|---|
| x16 | b | 6 | 112.617 | 112.211 | 39.878 | 60.250 | 2.847 | 4.150 | 112.522–113.013, 0.4 % |
| x16 | f | 6 | 102.468 | 102.075 | 29.381 | 60.546 | 2.861 | 4.146 | 102.036–102.556, 0.5 % |
| c1 | b | 6 | 3.650 | 3.638 | 0.572 | 2.602 | 0.183 | 0.185 | 3.632–3.725, 2.5 % |
| c1 | f | 6 | 3.690 | 3.667 | 0.578 | 2.627 | 0.184 | 0.184 | 3.681–3.785, 2.8 % |

x16: f/b step 0.9099 (-9.0 %), step-io 0.9097, momentum 0.7368 (-26.3 %), poisson 1.0049; step ranges separate
c1: f/b step 1.0109 (+1.1 %), step-io 1.0079, momentum 1.0109 (+1.1 %), poisson 1.0095; step ranges OVERLAP

- **x16 np 4 (out of cache): step −9.0 %, `momentum` −26.3 %**, step ranges separate (b 112.52–113.01, f 102.04–102.56 ms); `poisson`,
  `halo` and `sgs` unchanged (±0.5 %). Against the pre-registration (step −7..−9 %, `momentum` −20..−26 %): **at the fast edge** of both
  bands, `momentum` 0.3 points beyond. The band assumed time ∝ bytes at 184 B per cell-stage; at the ~162 B effective traffic the roofline
  record allows, the same 48 B are 30 %, so −26.3 % sits inside 26–30 %. The tendencies' bytes are the whole effect.
- **C1 np 4 (in cache): +1.1 %** (ranges overlap), inside the pre-registered ±3 %: no byte bound there, and the FP32 ↔ FP64 conversions
  cost about as much as they save.
- `step-io` (the restart save at the end removed) gives the same ratios (0.9097 / 1.0079).
- b at x16 np 4 (112.6 ms) is in line with the v8 candidate's lab-4 point with A-049 alone (113.2 ms, `v8d1-timing-lab-12900k-4`):
  out of cache, A-050's divisions matter less too.

## Accuracy (jobs 437 d1 / 438 lab-2 / 439 lab-4)
C1 base 40×50×48, all three keys, branch 78a4d7d, run.noise 0.30 (d1, job 437) / 0.29 (lab-2, 438) / 0.31 (lab-4, 439), v7 recipe
(`a046acc.inc` = `a050acc.inc` with the key added), untimed, 18:44–18:57 UTC. `eval_a049.py results/a046/acc a046 tf` (`eval-n3.txt`):
compare.py face statistic against pimpleFoam o007, B.1 via `bench/score.py`, A-044's rule against the R1–R5 CFL-1.0 ensemble.

| q | ensemble mean (n = 5) | FP32 tendencies (n = 3) | shift / tolerance | per run (n030 / n029 / n031) |
|---|---|---|---|---|
| $U^+$ ε | 0.0532 | 0.0519 | −0.0013 / 0.0033 | 0.0511 / 0.0527 / 0.0521 |
| $u'^+$ ε | 0.0582 | 0.0571 | −0.0011 / 0.0037 | 0.0549 / 0.0545 / 0.0620 |
| $v'^+$ ε | 0.0726 | 0.0684 | −0.0042 / 0.0081 | 0.0704 / 0.0686 / 0.0662 |
| $w'^+$ ε | 0.0802 | 0.0785 | −0.0018 / 0.0111 | 0.0799 / 0.0766 / 0.0790 |
| $uv^+$ ε | 0.0218 | 0.0220 | +0.0003 / 0.0013 | 0.0222 / 0.0225 / 0.0215 |
| $\mathrm{Re}_\tau$ | 400.77 | 400.38 | −0.39 / 1.50 | 399.97 / 400.70 / 400.47 |

B.1 PASS in all three; window-mean Δt 0.2841 / 0.2849 / 0.2865. **SURVIVES**: every shift is inside its tolerance, the largest relative
one $v'^+$ (52 % of it).

## Verdict
Pre-registered rule: adopt opt-in iff the x16 np 4 step gain is ≥ 3 % and the accuracy survives n = 3. Both hold (−9.0 %; SURVIVES).
**Adopt as opt-in** (PR from `aniruddh/A-046-fp32-rk-tendencies`; orch reviews). Not in any card; the default is Aniruddh's choice.
- **Where it applies:** where the momentum kernels run out of cache. The target's weak-scaling blocks run out of cache (v8c: 1.64 M cells per rank),
  so the bandwidth-bound regime is the relevant one there (CLAUDE.md rule 10: the bound, not the laptop). In cache it does nothing.
- **Not a claim:** a component timing on one machine. A speedup is quoted only from a CLAIMABLE scorecard.
- **Next bytes in `momentum`** (from the same count): `rhs` reads u, v, w, ν (32 B) and the RK update reads u, v, w, p and writes u, v, w
  (80 B with write-allocate). FP32 state (u, v, w, p, ν) is the larger, riskier slice of A-046; it would need its own accuracy test.
