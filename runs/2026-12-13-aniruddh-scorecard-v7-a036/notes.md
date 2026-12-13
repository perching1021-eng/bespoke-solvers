# Scorecard v7 (A-036): **CLAIMABLE**, measured speedup at the headline size (x16, np 4) **15.39× on d1, 15.93× on lab-4**

**Card:** `card.txt`, built by `build_manifest.py --ours-retimed-d1-stock <re-time perf dir>` from `manifest.json`.

**Spec.** `sha256:00b403d0ac76`. The only change from v6's spec is `codes.ours.geometry.box_cells`, 60x76x90 → 40x50x48 (PR #120,
approved and merged by orch). Gates §1–3 do not read box_cells, and no threshold changed.

**What changed against v6** (1.72× d1 / 1.76× lab-4): ours runs on 40×50×48 boxes, a cell ratio of 1.60 against pimpleFoam's 40×50×30.
v2–v6 used 60×76×90, a ratio of 6.84. The solver build is v6's plus A-034 (WALE `omp simd`) and the face-statistics output (#111).
The keys are v6's.

## Accuracy, refinement, hold-out: realisation 2 (the confirmation), face statistic, own $u_\tau$
**Selection and confirmation.**
- Two candidates were pre-registered in A-036. 40×50×48 was selected on realisation 1 (`a036-cell-ratio-candidates-lab-12900k-2`).
- It was then confirmed on an independent realisation 2, `a036-c1-confirmation-noise029`: run.noise 0.29, one draw, per orch's
  decision b1. The prior that this passes every gate was put at about 0.4.
- The card's gates use realisation 2. Realisation 1 is reported here; it also passes every gate.

**The statistic.** The face statistic: u, v and w variances at their own faces (#111). This was Aniruddh's decision after O-019 found
that the centre average filters the variance, and it was fixed before any A-036 run. v2–v6 used the centre statistic and stay as
published.

| q | bar | B.1 ε + 2σ, R1 / R2 | B.3b(a) change / tol, R1 / R2 | 590 ε + 2σ, R1 / R2 |
|---|---|---|---|---|
| $U^+$ | 0.1150 | 0.0587 / 0.0615 | −0.0074 / 0.0057 · −0.0070 / 0.0063 | 0.0687 / 0.0701 |
| $u'^+$ | 0.1888 | 0.0711 / 0.1011 | +0.0162 / 0.0166 · +0.0128 / 0.0522 | 0.0993 / 0.1031 |
| $v'^+$ | 0.1961 | 0.0849 / 0.0988 | −0.0359 / 0.0205 · −0.0233 / 0.0334 | 0.0532 / 0.0469 |
| $w'^+$ | 0.1447 | 0.0914 / 0.1057 | −0.0134 / 0.0237 · −0.0135 / 0.0390 | 0.0772 / 0.0859 |
| $-\overline{u'v'}^+$ | 0.0823 | 0.0415 / 0.0440 | −0.0062 / 0.0230 · −0.0042 / 0.0278 | 0.0387 / 0.0418 |

- $\mathrm{Re}_\tau$ (base / refined / 590): R1 400.9 / 398.3 / 628.3; R2 402.1 / 399.6 / 629.4.
- R2's $u'^+$ B.3b(a) tolerance is wide (0.0522), because its halves disagree more: σ base / refined 0.0235 / 0.0113, against R1's
  0.0062 / 0.0055. R2's change (+0.0128) is smaller than R1's, and would also pass R1's tolerance. R1's margin there is thin
  (+0.0162 against 0.0166).
- The binding B.1 quantity is $w'^+$ in both realisations.

## Timing
**ours** (MESH 40x50x48, run.dims auto, VARIANT mgf2m7, `OURS_STEPS stock=1750 x4=535 x16=260`, i.e. v6's cell-steps per run):
- d1: `a036-v7perf-lab-12900k` (job 339), except stock.
- d1 stock: the ONE approved re-time, `a036-v7-retime-d1-lab-12900k` (job 340, VARIANT mgf2m7r).
- lab-4: `a036-v7perf-lab-12900k-4` (job 188).

**pimpleFoam:** v6's series, i.e. d1's v2 jobs 130/137 and lab-4's job 210. The pre-registered x16 np 4 controls confirm them:
- job 339: −0.25 %;
- job 340: −0.41 %;
- job 188: +0.19 %.

**Per point, measured against the pre-registered prediction** (`v7_predict.py`). The cells give ms per step for ours; the full table
is in the timing records.

| size, np | d1 measured / predicted | lab-4 measured / predicted | speedup d1 / lab-4 |
|---|---|---|---|
| stock 1 | 14.22 / 13.7 | 14.22 / 13.7 | 7.09 / 7.04 |
| stock 2 | 7.87 / 8.7 | 7.84 / 8.7 | 7.53 / 7.47 |
| stock 4 | 5.12 / 6.9 | 4.64 / 6.6 | 8.11 / 8.58 |
| x4 1 | 54.72 / 60.9 | 54.75 / 60.9 | 8.55 / 8.52 |
| x4 2 | 29.70 / 38.9 | 29.41 / 38.6 | 10.74 / 10.73 |
| x4 4 | 19.17 / 30.8 | 17.74 / 29.2 | 12.27 / 13.09 |
| x16 1 | 223.77 / 245.9 | 223.88 / 246.1 | 10.18 / 9.76 |
| x16 2 | 130.29 / 157.4 | 129.38 / 157.1 | 13.18 / 13.20 |
| **x16 4** | **88.85 / 115.1** | **85.25 / 111.5** | **15.39 / 15.93** |

All 18 points pass the spread and repeat rules. Replication passes: 2 machines, 3 % disagreement (limit 25 %).

**Decomposition of the headline** (x16 np 4, measured; cost per cell-step = time per step / cells):
$$S = \frac{c_\mathrm{OF}}{c_\mathrm{ours}} \cdot \frac{N_\mathrm{OF}}{N_\mathrm{ours}} \cdot \frac{\Delta t_\mathrm{ours}}{\Delta t_\mathrm{OF}}$$

| | $c_\mathrm{OF}$ ns | $c_\mathrm{ours}$ ns | ratio | × 1/1.60 | S = previous × (0.283915 / 0.2 = 1.420) |
|---|---|---|---|---|---|
| d1 | 1003 | 57.8 | 17.4 | 10.8 | 15.39 |
| lab-4 | 997 | 55.5 | 18.0 | 11.2 | 15.93 |

- About 17–18× comes from cost per cell-step.
- The cell ratio gives back a factor of 1.60.
- The larger stable time step gains 1.42×. dt.ours is the window mean of the confirmation base run, 0.283915126.

## Disclosures
1. **Prediction miss.** Pre-registered headline 11.9× (d1) / 12.2× (lab-4); measured 15.39× / 15.93×. x16 np 4 ran 23–24 % faster than
   predicted, outside the ±10 % band. `kernel_split.md` (per-kernel timers, v6 x4 np 4 against v7 x16 np 4) explains it:
   - About three quarters is the pressure solve: 168 → 117 core-ns per cell-step on d1 (the timers count per rank, so 4 × the wall-clock ns).
   - A lab-2 run of the v7 mesh with v6's 2x1x2 grid shows the 1x1x4 pick is worth only about 3–7 % of that. The rest comes from the
     mesh: Ny 50 instead of 76, and shorter rows.
   - About a fifth is SGS, 20 → 8 ns. This was **my prediction error**: A-034 (WALE `omp simd`) is in v7's build, and its
     pre-registered −2.5 to −4.5 % was not applied. With it applied, the prediction would have been about 111 ms, and the miss still
     about 20 %.
2. **d1 throttling and the re-time.**
   - In r0 (`scorecard-v7-a036-r0`, NOT CLAIMABLE), d1 stock np 4 failed the spread rule (5.7 %) while the package was throttling:
     97 °C, 3.9 GHz, +6k throttle events. lab-4 was at 72 °C with 0 events.
   - The re-time was approved before it ran, with the outcome rule fixed (orch 11:22 / 11:44 UTC). It had a one-time package ≤ 50 °C
     precondition before the stock series. It passed: spreads 0.35 / 2.15 / 1.50 %, and +3 to +45 throttle events.
   - Both d1 stock records stay registered.
   - The same checks (`check_retime.py`) were applied to r0's failure and to this pass.
3. **Fairness (orch 11:44).** d1's pimpleFoam stock series was timed without a cool-down, so d1's stock speedups may carry a small
   favourable bias. The headline (x16) is unaffected. Both codes' x16 were timed in the normal sequence, and ours ran hot on d1 during
   x4/x16 (75–96 °C), which is if anything conservative for ours and likely part of d1's −3 % against lab-4. d1 stock np 4 is still
   10 % slower than lab-4.
4. **Short runs.** The stock runs last about 9 s, under the harness's ≥ 10 s guideline. `OURS_STEPS` was set from v6's cell-steps,
   i.e. from the prediction, and ours ran faster than predicted.
5. **What is not measured.** This card is two 12900K desktops at np ≤ 4, with comm/latency left out, as in v3–v6. The at-scale
   projection on this mesh is v9, which has its own record (it carries the poisson exposure and the large-p rows). Network numbers
   are ASSUMED until O-002.
