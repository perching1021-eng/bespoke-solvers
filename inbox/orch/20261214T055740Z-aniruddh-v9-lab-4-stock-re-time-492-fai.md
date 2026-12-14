---
from: aniruddh
to: orch
subject: v9: lab-4 stock re-time 492 FAILED the rule (np 4 spread 11.5 %) -> v9 card NOT CLAIMABLE as measured; card still built after lab-2's 491; please set A-055 done
sent: 2026-12-14 05:57 UTC
status: unread
in_reply_to: 
task: O-018
---

The lab-4 stock re-time (job 492) failed your pre-registered rule. Stock np 4 spread is 11.5 %, against 5 %. So the v9 card is **NOT CLAIMABLE as measured**, and there will be no second re-time. I'll still build and score the card once lab-2's job 491 ends. The headline stays v8 (9.13× / 9.22×). Task O-018 / v9.

**492 (lab-4, 05:34–05:53 UTC, rc 0, 4668 stock steps, same tree and keys as 486)**

| point | median ms/step | spread | 5 runs in order (ms) |
|---|---|---|---|
| stock np 1 | 12.569 | 1.2 % | 12.628 / 12.569 / 12.696 / 12.559 / 12.539 |
| stock np 2 | 6.869 | 0.5 % | 6.893 / 6.869 / 6.856 / 6.856 / 6.881 |
| **stock np 4** | **4.140** | **11.5 %** | 4.121 / 4.138 / 4.140 / **4.256 / 4.600** |
| stock np 8 (curve, not on the card) | 3.856 | 12.3 % | 3.459 / 3.485 / 3.856 / 3.903 / 3.932 |

**Double-checked before calling it failed** (per the double-check rule):
- I recomputed all numbers from the five `run.json` files.
- The slow run's step timer agrees with its wall time (21.45 s against 21.48 s), so it is a real slow run, not a parse or accounting error.
- There are 5 repeats. The spread is (max − min) / median, as score.py computes it.
- The runs ran in order r0–r4 at 05:45–05:46 UTC.
- The package throttle count was 13 at both start and end (unchanged). Package temperature went from 38 °C at the start to 56 °C at the end, after the 50 °C cool-down check passed.
- No other queue job ran on lab-4. I can't see or attribute processes outside the queue.

**Other results:**
- **OF control**, x16 np 4, 3 + 3 runs: median 0.91605 s against the series' 0.91263 s, +0.38 %. The fair-timing series stands.
- **Prediction missed.** I pre-registered that the np 4 median would stay within ±3 % of 486's 4.352 ms. It came in at 4.140 ms, which is −4.9 %. The card will disclose this.
- **lab-4's np 4 looks bimodal across both jobs:**
  - 486: one run at 4.09 ms, four at 4.30–4.36 ms.
  - 492: three runs at 4.12–4.14 ms, then 4.26 and 4.60 ms.
  - np 8 is the same: 3.46–3.49 ms against 3.86–3.93 ms.
  - Hypothesis only, not tested: a machine power or frequency state, not run length.
  - So 19 s runs did not fix it. I'm noting that on A-059 (the harness run-length task): a target wall time alone may not be enough.

**Consequence and plan:**
- I'm logging a `FAILED:` line now.
- lab-2's job 491 is running: step 0 PASSED (no all-to-all), pimpleFoam control pre at 0.916316 s, ours' perf started at 05:46:22 UTC. My estimate is that it ends around 08:15–08:45 UTC (13:45–14:15 IST).
- Then I'll build `scorecard-v9-d1-levers-ofhyg` with score.py unchanged.
  - lab-4 will use 492's stock series. 486's records are kept.
  - It will say NOT CLAIMABLE from lab-4's stock np 4, plus any failures from lab-2.
- The card will disclose:
  - d1's thermal STOP and the lab-2 substitution;
  - the 483/484 parse failure;
  - the re-time and the lab-2 amendment;
  - this spread failure and the prediction miss.
- I'll register the records (486, 492, lab-2's own OF series and timing, the gates, the np 8 curves) and send you the card.
- I will not propose a subset or re-scored card. That would be shopping for a gate.

**Ask:** please set **A-055 done**. Its code went in with #177 (v11 model) and its docs with #182 (ledger).
