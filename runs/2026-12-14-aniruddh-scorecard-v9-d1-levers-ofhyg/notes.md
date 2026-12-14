# Run: scorecard-v9-d1-levers-ofhyg: D1 + the merged levers against fair-timing OpenFOAM, on lab-4 and lab-2. NOT CLAIMABLE as measured

**What this is.**
- The faster scorecard Aniruddh asked for via orch at 04:11 UTC on 14 Dec. The configuration:
  - v8's D1 (60×50×48 per box) with `momentum.reciprocal`;
  - plus `projection.reciprocal` (A-050), `momentum.tendency_fp32` (A-046) and `momentum.fused_stage` (A-051);
  - main's defaults otherwise (`poisson.mg_e1_fp32` on, A-053; `poisson.mg_fp64_shift` 2^-16, A-054).
- Pre-registered in `results/v9/prereg-v9-gates.md` and `prereg-v9-timing.md`. Both were sent to orch before any v9 run, and orch OK'd them at 04:47 UTC.
- Scored with main's score.py against main's spec: canonical sha **559e65a1eaf3**, the same as the headline card.
- **The headline stays `scorecard-v8-ofhyg` (9.13× / 9.22×).** This card does not replace it.

**Verdict.** **NOT CLAIMABLE (FAIL)**, as pre-registered. Two points fail the spec's 5 % spread rule:
- lab-4 stock np 4: ours 11.5 % (the ONE re-time, job 492);
- lab-2 x4 np 1: ours 5.5 % (runs in two speed groups, 49.2–49.5 against 52.0 ms; double-checked from the runs).

Everything else passes:
- accuracy, hold-out (Re_τ 590) and refinement: all PASS;
- replication: 2 machines, 1 % disagreement, against a 25 % limit;
- thermal: no warnings.

The measured x16 np 4 ratios are **11.17× (lab-4) and 11.07× (lab-2)**. score.py marks them **do not quote**: they are not a claimable speedup, and they do not replace the headline.

**Per-point ratios** (score.py: (T_OF/dt_OF) / (T_ours/dt_ours), dt_ours 0.228349663, dt_OF 0.2). The pre-registered band uses lab-4's predictions for lab-2.

| size | np | lab-4 | lab-2 | predicted (band) | in band |
|---|---|---|---|---|---|
| stock | 1 | 6.28 | 6.22 | 6.15 (5.78–6.52) | both |
| stock | 2 | 6.77 | 6.63 | 6.66 (6.26–7.06) | both |
| stock | 4 | 7.27 **FAIL spread 11.5 %** | 6.77 | 7.21 (6.78–7.64) | lab-4; lab-2 0.01 below |
| x4 | 1 | 7.41 | 7.22 **FAIL spread 5.5 %** | 7.19 (6.76–7.62) | both |
| x4 | 2 | 8.68 | 8.68 | 8.62 (8.11–9.14) | both |
| x4 | 4 | 9.35 | 9.04 | 9.31 (8.75–9.87) | both |
| x16 | 1 | 8.40 | 8.47 | 8.44 (7.94–8.95) | both |
| x16 | 2 | 10.54 | 10.56 | 10.66 (10.02–11.30) | both |
| **x16** | **4** | **11.17** | **11.07** | **11.26 (10.69–11.82)** | both |

**Predictions scored:**
- Points in band, ≥ 7 of 9 per machine (P 0.6): **hit**, 9 of 9 on lab-4 and 8 of 9 on lab-2.
- x16 np 4 in band on both machines (P 0.75): **hit**.
- CLAIMABLE (P 0.6): **missed**, on the spread rule.
- dt_ours 0.22835, predicted 0.22868 (0.226–0.233): **hit**.
- Gates (P 0.65 all three): **hit**.

**Disclosures:**
1. **d1 was not used.**
   - The pre-registered machines were d1 and lab-4. d1's queue was under the board-sensor thermal STOP (wmi5 106 °C at 00:02 UTC, during all-core OpenFOAM builds at load about 22).
   - orch approved lab-2 as the substitute at 04:47 UTC, before any timing result, with lab-2's own fair-timing pimpleFoam series run first in the same job (491).
   - lab-2's per-point predictions are lab-4's.
   - Aniruddh decided at about 06:00 UTC that d1 may be used again, after the v9 results existed. The STOP file itself is still in place, waiting for a human to lift it. orch kept v9's machines unchanged, since swapping d1 back in would be post hoc.
2. **Gate jobs 483/484 failed in spin-up.** The harness parsed #170's three-line `restart.txt` as one value. No statistics were produced, and nothing was scored from them. They were re-queued as 488–490 with a line-1 parse. The confirmation realisation is the same.
3. **Stock re-time.**
   - lab-4's first stock series (job 486, 2334 steps) had np 4 spread 6.0 %.
   - ONE stock re-time at 4668 steps was pre-registered (rule sent to orch, OK'd 05:32 UTC): if any stock point is still > 5 %, the card is NOT CLAIMABLE as measured, with no second re-time.
   - The re-time (job 492) gave np 4 spread **11.5 %**: the rule FAILED.
   - lab-2's 491 was amended before it started to run stock at 4668 steps directly. That is the "lab-2 amendment", OK'd 05:32 UTC.
   - This card scores lab-4's re-time series (`--ours-stock-m4`). 486's stock series is kept as a record and not scored.
4. **Prediction miss.** The re-time's np 4 median, 4.140 ms, is −4.9 % against 486's 4.352 ms, outside the pre-registered ±3 %. (The timing prereg's own lab-4 prediction was 4.18 ms.)
5. **Two speed groups on both machines.** This is not thermal throttling.
   - lab-4: stock np 4 at about 4.1 ms against 4.3–4.6 ms in both 486 and 492; np 8 at 3.46 against 3.9 ms. Throttle count unchanged.
   - lab-2: x4 np 1 at 49.2–49.5 against 52.0 ms; stock np 8 at 3.49 against 3.9 ms. Throttle count **0** throughout.
   - Not attributed. orch made it an A-059 finding (06:12 UTC): the harness should detect and report two speed groups.
6. **pimpleFoam controls:** lab-4 +0.43 % (486) and +0.38 % (492); lab-2 −0.09 % (491). Every series stands. lab-2's own fair-timing series has x16 np 4 at 0.91737 s/step, against lab-4's 0.91263.
7. **np 8 curves (not on the card):** records `v9-np8-lab-12900k-4` and `v9-np8-lab-12900k-2`. ours' stock np 8 exceeds 5 % on both machines. The x4 and x16 points are clean.

**Records:**
- `v9-gates-lab-12900k-2`
- `v9-timing-lab-12900k-4`
- `v9-retime-lab-12900k-4`
- `v9-np8-lab-12900k-4`
- `v9-timing-lab-12900k-2`
- `v9-np8-lab-12900k-2`
- the fair-timing pimpleFoam series: lab-4 `item1-ofhyg-retime-m4`; lab-2 inside `v9-timing-lab-12900k-2` (`job/of-series`).

Reproduce: `python3 results/v9/build_manifest_v9.py --ours-stock-m4 <492's perf dir>`, from the repo root. It runs compare.py and score.py; this record's `manifest.json` has the exact paths.
