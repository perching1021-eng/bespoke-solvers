# Scorecard v8 CANDIDATE (O-020, D1 + A-049): **CLAIMABLE**; measured speedup at the headline size (x16, np 4) **9.58× on d1, 9.66× on lab-4**. NOT the headline.

**The headline stays v7 (15.39× d1 / 15.93× lab-4, `scorecard-v7-a036`) until Aniruddh chooses** (Aniruddh's REPLACE via orch, 17:19 UTC
13 Dec). This card is the one candidate Aniruddh asked for: ours on 60×50×48 boxes (O-020's D1) with A-049's `momentum.reciprocal` on.

**Card:** `card.txt`, built by `build_manifest_v8d1.py` from `manifest.json`. Pre-registration: `prereg-v8d1.md`, sent to orch at
17:26 UTC, before any run of this realisation.

**Spec.** DRAFT PR #152 (branch `aniruddh/O-020-v8-spec-d1`), canonical sha `c5c499156873`, scored with `score.py --spec`. The only
change from main's spec is `codes.ours.geometry.box_cells` 40x50x48 → 60x50x48. Gates §1–3 do not read box_cells, and no threshold
changed. **The spec change is pending Aniruddh; #152 is never merged by an agent.** `SPEC-CHANGE:` logged.

**Build.** d8b53e4 on `aniruddh/v8-d1-preview` = main 505b3bc + A-049 (3ce2381) cherry-picked. Every gate and timing run checked that its
`solvers/` tree equals 3ce2381's before running. **Tree rule satisfied:** PR #151 was approved and squash-merged by orch at 17:36:58 UTC
as **2f7d2f5**; main at the card's build (**7a16b0f**, = 2f7d2f5 + #153 kb) has `solvers/ bench/ cases/` equal to d8b53e4's (`git diff --quiet`,
checked by both agents). So the runs built from d8b53e4 are runs of main's code.

## Accuracy, refinement, hold-out: the confirmation realisation (run.noise 0.34), face statistic, own $u_\tau$
**Selection and confirmation.**
- D1 was selected on O-020's three realisations (run.noise 0.30 / 0.29 / 0.31, `o020-finer-scorecard-mesh`): B.1 3/3, B.3b 3/3,
  pooled face $u'^+$ change −0.0036 (cancellation REMOVED).
- This card's gates come from a fresh realisation, run.noise **0.34** (drawn 17:24:46 UTC, SystemRandom, uniform 0.25–0.35 excluding
  0.26–0.33), lab-2 jobs 426 / 427 / 428, with the key on. The selection runs did not have the key; A-049 is rounding-level.

| q | bar | B.1 ε + 2σ | B.3b(a) change / tol | 590 ε + 2σ |
|---|---|---|---|---|
| $U^+$ | 0.1150 | 0.0385 PASS | −0.0153 / 0.0057 PASS | 0.0458 PASS |
| $u'^+$ | 0.1888 | 0.0500 PASS | −0.0189 / 0.0275 PASS | 0.0631 PASS |
| $v'^+$ | 0.1961 | 0.0904 PASS | −0.0308 / 0.0205 PASS | 0.0523 PASS |
| $w'^+$ | 0.1447 | 0.0851 PASS | −0.0207 / 0.0297 PASS | 0.0821 PASS |
| $-\overline{u'v'}^+$ | 0.0823 | 0.0305 PASS | −0.0081 / 0.0106 PASS | 0.0324 PASS |

- $\mathrm{Re}_\tau$ (base / refined / 590): **394.5 / 388.6 / 612.5**; predicted 391–396 / 385–390 / 605–625: all in range.
- Window-mean Δt (base / refined / 590): 0.22868 / 0.15306 / 0.08386. Base predicted 0.226–0.233: in range.
- **B.3b on the face statistic: every error falls under refinement**, including $u'^+$ (−0.0189, tol 0.0275). The u'+ cancellation that v7
  discloses is absent in this realisation too (the three selection runs: pooled −0.0036).
- The binding B.1 quantity is $v'^+$ by ε + 2σ (0.0904 / 0.1961) and $w'^+$ by margin to its bar (0.0851 / 0.1447).
- Config diffs (score.py): base vs refined 7 keys (grid.*, io.*, run.init, time.steps), base vs 590 8 keys (+ case.Ubulk); disallowed: none.
  run.noise 0.34, momentum.reciprocal true, time.cfl 1.0, mixed multigrid in all three.
- Predictions (prereg §2): B.1 PASS P 0.9, B.3b PASS P 0.85, 590 PASS P 0.85, all three P 0.65: **all three passed**.

## Timing
**ours** (MESH 60x50x48, run.dims auto, VARIANT mgf2m7rcp; x4 and x16 from the first series, stock from the ONE re-time, VARIANT
mgf2m7rcpr, per its rule; picks 1x1x1 / 1x1x2 / 1x1x4 at every size, as step 0 predicted):
- d1: `v8d1-timing-lab-12900k` (job 424; x4, x16) and `v8d1-retime-lab-12900k` (job 431; stock).
- lab-4: `v8d1-timing-lab-12900k-4` (job 425; x4, x16) and `v8d1-retime-lab-12900k-4` (job 432; stock).
- Step 0 (both): build `-Werror`, ctest 12/12, x16 np 4 `--mpicount`: **all-to-all calls 0** (Allreduce 7.6, Isend/Irecv 453.5, Waitall
  224.7, Gather/Scatter 9.1 per rank per step).

**pimpleFoam:** v6's series, i.e. d1's v2 jobs 130/137 and lab-4's job 210 (as v7). The pre-registered x16 np 4 controls (3 + 3) confirm
them every time: job 424 −0.08 %, job 425 +0.06 %, job 431 −0.19 %, job 432 +0.00 % (rule ±3 %).

**Per point, measured against the pre-registered prediction** (`prereg-v8d1.md` §4; card values, 4 significant figures):

| size, np | d1 ms measured / predicted | lab-4 ms measured / predicted | speedup d1 (band) | speedup lab-4 (band) | quality d1 / lab-4 |
|---|---|---|---|---|---|
| stock 1 | 13.33 / 16.57 | 13.32 / 16.57 | 6.10 (4.47–5.47, ABOVE) | 6.06 (4.44–5.43, ABOVE) | ok / ok |
| stock 2 | 7.68 / 9.17 | 7.26 / 9.14 | 6.21 (4.75–5.81, ABOVE) | 6.49 (4.71–5.76, ABOVE) | ok / ok |
| stock 4 | 5.02 / 5.97 | 4.35 / 5.41 | 6.66 (5.12–6.25, ABOVE) | 7.37 (5.41–6.61, ABOVE) | ok / ok |
| x4 1 | 54.01 / 63.78 | 53.63 / 63.81 | 6.98 (5.39–6.59, ABOVE) | 7.00 (5.37–6.57, ABOVE) | ok / ok |
| x4 2 | 32.12 / 34.62 | 30.80 / 34.28 | 8.00 (6.77–8.28, in) | 8.25 (6.77–8.27, in) | ok / ok |
| x4 4 | 23.44 / 22.34 | 22.43 / 20.68 | 8.08 (7.74–9.46, in) | 8.34 (8.26–10.09, in) | ok / ok |
| x16 1 | 222.90 / 260.80 | 222.90 / 260.93 | 8.23 (6.42–7.85, ABOVE) | 7.90 (6.16–7.52, ABOVE) | ok / ok |
| x16 2 | 145.80 / 151.85 | 144.00 / 150.79 | 9.49 (8.31–10.16, in) | 9.55 (8.33–10.18, in) | ok / ok |
| x16 4 | 115.00 / 103.55 | 113.20 / 99.36 | 9.58 (9.71–11.86, BELOW) | 9.66 (10.05–12.28, BELOW) | ok / ok |

All 18 points pass the spread and repeat rules (stock: after the re-time). Replication passes: 2 machines, 1 % disagreement (limit 25 %).
The headline point is **below** its pre-registered band on both machines (d1 just under); 10 of 18 point-machine pairs are above their band,
6 in it, 2 below: see disclosure 10.

**Measured timer shares** (median over 5 repeats of each timer's mean ÷ `step`'s; first series 424/425; the re-timed stock series agree to
within 0.004):

| size, np | momentum share d1 / lab-4 | poisson share d1 / lab-4 | sgs share d1 / lab-4 | repeats d1 / lab-4 |
|---|---|---|---|---|
| stock 1 | 0.245 / 0.245 | 0.613 / 0.613 | 0.076 / 0.076 | 5 / 5 |
| stock 2 | 0.228 / 0.226 | 0.626 / 0.629 | 0.069 / 0.069 | 5 / 5 |
| stock 4 | 0.194 / 0.196 | 0.659 / 0.654 | 0.060 / 0.060 | 5 / 5 |
| x4 1 | 0.256 / 0.256 | 0.611 / 0.610 | 0.074 / 0.075 | 5 / 5 |
| x4 2 | 0.255 / 0.258 | 0.615 / 0.613 | 0.065 / 0.065 | 5 / 5 |
| x4 4 | 0.289 / 0.300 | 0.585 / 0.575 | 0.049 / 0.046 | 5 / 5 |
| x16 1 | 0.279 / 0.278 | 0.592 / 0.592 | 0.072 / 0.072 | 5 / 5 |
| x16 2 | 0.301 / 0.304 | 0.580 / 0.576 | 0.056 / 0.056 | 5 / 5 |
| x16 4 | 0.348 / 0.357 | 0.537 / 0.530 | 0.039 / 0.037 | 5 / 5 |


**Decomposition of the headline** (x16 np 4, measured; cost per cell-step = time per step / cells):
$$S = \frac{c_\mathrm{OF}}{c_\mathrm{ours}} \cdot \frac{N_\mathrm{OF}}{N_\mathrm{ours}} \cdot \frac{\Delta t_\mathrm{ours}}{\Delta t_\mathrm{OF}}$$

| | $c_\mathrm{OF}$ ns | $c_\mathrm{ours}$ ns | ratio | × 1/2.40 | S = previous × (0.228683 / 0.2 = 1.143) |
|---|---|---|---|---|---|
| d1 | 1003 | 49.9 | 20.1 | 8.38 | 9.58 |
| lab-4 | 997 | 49.1 | 20.3 | 8.45 | 9.66 |

- Against v7 (17.4 / 18.0 × 1/1.60 × 1.420): cost per cell-step is 14 % / 12 % lower (57.8 → 49.9 ns, 55.5 → 49.1 ns: A-049 plus longer
  rows), the cell ratio gives back 1.50× more (2.40 against 1.60) and Δt is 19 % smaller (0.2287 against 0.2839, O-020's finding that the
  CFL sum is only half $x$). Net: 15.39 × 1.155 × 0.667 × 0.805 ≈ 9.55 (d1), against 9.58 measured.

## Disclosures
1. **Candidate, not the headline.** v7 stays the headline until Aniruddh chooses. v7's own disclosure (B.3b 4 of 5 realisations; urms+
   worsens under refinement in all five, pooled +0.011) is what D1 addresses: D1's pooled change is −0.0036 over the three selection
   runs, and **−0.0189** (tol 0.0275) in this card's confirmation realisation.
2. **Spec change pending Aniruddh.** box_cells 60x50x48 (draft #152). Without it, this card cannot score against main's spec.
3. **A-049 (`momentum.reciprocal`) is enabled.** It is opt-in (default false; default bitwise identical to main), PR #151, approved and
   merged by orch at 17:36:58 UTC (2f7d2f5). Its effect is rounding-level per step (multiplication by reciprocals instead of 48 divisions per cell per
   stage). With the FP32-correction multigrid the 1-ulp differences grow to ~1e-10 in 40 steps (job 412); FP64 MG/FFT stay at 1e-15.
   The gates here are run with the key on, so they judge it directly. Its separate ensemble (A-049 runs 408/410, n = 2) is a diagnostic
   only: all six statistics in tolerance of the R1–R5 ensemble.
4. **Δt prediction misses (O-020).** The pre-registered Δt for D1 and D0 assumed an x-limited CFL and missed by +23 % / +12 %
   (favourably). The split model (x 0.49 / y 0.31 / z 0.20) explains both, post hoc. This card's Δt prediction (0.226–0.233) used D1's
   measured window means: measured **0.22868** (in range).
5. **D0 stopped.** The D0 (50×50×48) v8 suite was pre-registered at 17:01 UTC and stopped at 17:23 UTC on Aniruddh's REPLACE (413 base kept: B.1
   PASS; 414 killed in spin-up; 417/418 killed in the ours x16 series). D0's cancellation was **reduced, not removed** (pooled +0.0050 ±
   0.0052 against C1's +0.0107 and D1's −0.0036). For information only: job 413, D0's confirmation base (run.noise
   0.26, key off, built before A-049), passed B.1 with Re_τ 398.3 and window-mean Δt 0.25175.
6. **One desktop model** (two i9-12900K, np ≤ 4), as in v3–v7; comm/latency not in this card; network numbers ASSUMED until O-002.
7. **Tutorial OpenFOAM settings** (the pimpleFoam tutorial case and its numerics, as in every card).
8. **Stock spread failures and the re-time.** With the pre-registered OURS_STEPS stock=1167 (v7's cell-steps per run), A-049 made the
   stock runs short: np 4 about 5.0 s (lab-4) / 5.9 s (d1), np 2 about 8.5–9.4 s, under the harness's ≥ ~10 s at np 4 guideline. Three
   stock points failed the 5 % spread rule: d1 np 2 7.0 %, d1 np 4 6.5 % (d1 throttled: +8168 events in its stock series, package
   44 → 75 °C), lab-4 np 4 7.3 % (bimodal: repeats 1–3 at 4.28–4.37 ms, 4–5 at 4.59–4.60 ms; no throttling, 53 °C). As measured, the card
   is NOT CLAIMABLE. ONE re-time of the stock size on both machines was proposed to orch at 17:52 UTC with the outcome rule fixed before it
   ran, OK'd by orch at 17:58 UTC to that rule exactly, and queued at 17:59 UTC as jobs 429 (d1) / 430 (lab-4). Those stopped at the tree check before any run: the check compared a short sha
   that the labs print with 8 characters, a bug in the check, not the tree. After a prefix-match fix they ran as **431 / 432** (18:00 UTC), the
   same single re-time (OURS_STEPS stock=2334; pass → the re-timed stock series replace both machines' stock series, whole series; any point > 5 % → NOT
   CLAIMABLE, no second re-time).
   **The re-time passed:** spreads d1 0.86 / 3.27 / 4.58 %, lab-4 0.59 / 0.66 / 2.52 % (np 1 / 2 / 4, 5 repeats each, np 4 runs 10.1–11.8 s);
   medians d1 13.33 / 7.68 / 5.02 ms, lab-4 13.32 / 7.26 / 4.35 ms, against the first series' 13.32 / 7.59 / 5.02 and 13.32 / 7.32 / 4.37 ms
   (the medians agree within 1.1 %; only the spreads changed). pimpleFoam controls −0.19 % (d1) / +0.00 % (lab-4): v6's series stands.
   d1 throttled again: +7900 events in the re-timed stock series (harness state, the same source as the first series' +8168), package
   43 → 74 °C at the end (1-min thermal.log samples peaked at 98 °C); lab-4 0 new events. The card uses the re-timed stock
   series on both machines (records `v8d1-retime-*`), and the first series stay registered (`v8d1-timing-*`).
9. **RECORD from the laptop.** The labs have no coord checkout; outputs were fetched and registered from the laptop after host
   redaction.
10. **Prediction miss at the headline point.** ours x16 np 4 measured 115.0 ms (d1) / 113.2 ms (lab-4) against the pre-registered 103.55 /
    99.36 ms (+11 % / +14 %, outside the ±10 % band, slower), while x16 np 1 ran faster than predicted (222.9 against 260.8 / 260.9 ms). The
    prediction applied A-049's step factor 0.777 (C1 stock np 4, job 407) to every point. The measured momentum share (timers, median of
    5 repeats, key on) is 0.19–0.20 at stock np 4, 0.29–0.30 at x4 np 4 and **0.35–0.36 at x16 np 4** (0.28 at x16 np 1), against 0.16 in
    job 407: the uniform factor does not hold at x16 np 4. Hypothesis, not tested: with the divisions gone, `momentum` is DRAM-bound when
    four ranks share memory at x16, so the key saves less there. Per-point shares are in the timing table.
