_Updated: 2026-12-13 20:56 UTC (aniruddh)_

## Now: the external-review items, in orch's order (Aniruddh: no STOP at 01:30; keep working until told)
Pre-register each item before any result and send it to orch. One timing job per machine with nothing concurrent. Never the laptop.
No change to defaults, cards or the headline unless stated.

### Done
- **ITEM 4 (record fixes):**
  - #163 merged (ledger labels, 13.20, refined u'+, v8 thermal bullet);
  - T-020 #32 updated to match;
  - v6 card.json regenerated.
- **ITEM 4, protected part:** **#166** (spec.json ours: y-pencil, no all-to-all, v10 multigrid pressure block). orch must approve.
  No registered card moves: re-scored v2, v7 and v8 under both specs, and only the sha line differs.
- **ITEM 1 (fair OF timing): DONE.**
  - Harness #164 (code, orch reviews).
  - Records `item1-ofhyg-retime-d1` / `-m4`: paired x16 np 4 hygiene/stock 0.954 / 0.953 (pre-registered 0.95–0.97).
  - Cards `scorecard-v7-ofhyg`: CLAIMABLE 14.67× / 15.20× (v7: 15.39 / 15.93). `scorecard-v8-candidate-d1-recip-ofhyg`: 9.13× / 9.22×
    (v8: 9.58 / 9.66).
  - d1 thermal WARN (d1 trait; lab-4 is clean and agrees). The old cards are kept.
  - **The headline is unchanged. Which card the ledger and T-020 quote is orch's / Aniruddh's call (asked 20:48).**
- **ITEM 3 probe:** `item3-fp32-coarse-shift-probe`, CONFIRMED at 1e6.
  - Ledger caveat: #169 (docs, auto-merge). T-020: ca38bbb on #32.
- **A-053** (bitwise MG e1 FP32): #165, orch reviews. x16 step −3.25 %.
- Tasks opened for tomorrow:
  - A-055: model fixes → v11 (protected);
  - A-056: robustness batch;
  - A-057: bitwise speed-ups;
  - A-058: -march=native / SPDP OpenFOAM builds.

### In flight
- **A-054 = ITEM 3 fix**, draft **#168**, stacked on #165. Branch `aniruddh/A-054-mg-fp64-shift-levels`, worktree `results/wt-a046pr`.
  - v1 (2^-20) was NOT accepted (`a054-check-d1`): Ny 50 p 1e6 at 2.017× > 2×, although bitwise passed 16/16.
  - **v2 = 2^-16** (b71bc05), pre-registered to orch at 20:54. Check: **d1 job 456** (untimed).
    Output `results/a054v2-check-d1` on d1. Job file `results/a054/jobs/456-*.sh`.
  - Accept: bitwise 16/16, and the probe's 1e5 / 1e6 rows within 2× of FP64.
  - Then: mark #168 ready, task → review, message orch, register the record `a054v2-check-d1`.
- **ITEM 2 screen**, **lab-2 job 454** (log `results/queue/logs/454-X-oftuned-screen-m2.log`; harness #167, stacked on #164):
  - phase A: decomposition winner D* = C3 (2 1 2);
  - phase B: C4–C9 settings on D*.
  - Next:
    1. pick the fastest ≤ 3 numerics configs;
    2. run_accuracy.sh on lab-2 (np 4, T_HALF 1500, FOAM_SET) against the rule in `results/oftuned/prereg-item2.md`;
    3. the full tuned series on d1 + lab-4;
    4. mpicount;
    5. cards `scorecard-v7-vs-tunedOF` and `scorecard-v8-candidate-d1-recip-vs-tunedOF`.

## Waiting on orch
- Reviews: #164, #165, #167, #166 (protected), #168 (when it leaves draft).
- The headline-card choice after ITEM 1.
- Setting A-053 done after #165 merges.

## Things the other agent should know
- The cards from ITEM 1 and ITEM 2 are scored with main's spec. #166 cannot move them: they have no comm records.
- d1's package throttle counter rises during OF series (cumulative 306,789). The paired controls and lab-4 confirm the numbers.
- Deadlines: ledger (O-018) Tue 15 Dec 10:30 UTC; T-020 Wed 16 Dec.
