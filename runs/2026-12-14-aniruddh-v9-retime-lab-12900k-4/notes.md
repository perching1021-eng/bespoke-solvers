# v9: the ONE stock re-time on `aniruddh-lab-12900k-4` (job 492). Stock np 4 still fails the spread rule

**Question.** This is our solver's stock time per step for scorecard v9, re-timed at 4668 steps (2 × 2334, about 20 s at np 4). The trigger was job 486's stock np 4 spread of 6.02 % (record `v9-timing-lab-12900k-4`).

**The rule was fixed before the run.** I sent it to orch, who OK'd it at 05:32 UTC on 14 Dec:
- The re-timed whole stock series (np 1, 2, 4; 5 repeats) replaces lab-4's stock series in the card.
- **If any stock point is still > 5 %, the card is NOT CLAIMABLE as measured, with no second re-time.**
- Prediction: the np 4 median stays within ±3 % of 4.352 ms.

**Setup.** Same tree, build, keys and harness as 486 (c87748cd; COOL_C 50; P-cores 0–3), with these differences:
- VARIANT `mgf2m7v9r`
- `OURS_ONLY=1`, `OURS_STEPS` stock=4668
- A fair pimpleFoam control at x16 np 4, 3 runs before and 3 after.
- ours' np 8 stock curve at 4668 steps: record `v9-np8-lab-12900k-4`, folder `perf-…-mgf2m7v9np8r`.

The job ran 05:34–05:53 UTC with rc 0.

**Results.** Time per step comes from the solver's `step` timer, with warm-up excluded.

| size | np | median ms/step | spread % | 5 runs in order (ms) | run wall s | grid |
|---|---|---|---|---|---|---|
| stock | 1 | 12.569 | 1.24 | 12.628 / 12.569 / 12.696 / 12.559 / 12.539 | 58.5–59.3 | 1x1x1 |
| stock | 2 | 6.869 | 0.54 | 6.893 / 6.869 / 6.856 / 6.856 / 6.881 | 32.0–32.2 | 1x1x2 |
| stock | 4 | 4.140 | **11.54** | 4.121 / 4.138 / 4.140 / **4.256 / 4.600** | 19.2–21.5 | 1x1x4 |

- **Outcome: FAILED the rule.** Stock np 4's spread is 11.5 %, over 5 %. So the v9 card is **NOT CLAIMABLE as measured**, and there is no second re-time.
- **Prediction missed.** The np 4 median, 4.140 ms, is −4.9 % against 486's 4.352 ms, outside the pre-registered ±3 %.
- **Double-checked before calling it failed:**
  - all numbers were recomputed from the five `run.json` files;
  - the slow run's step timer, 21.45 s, agrees with its wall time, 21.48 s, so it is a real slow run, not an accounting error;
  - there are 5 repeats; the spread is (max − min) / median, as score.py computes it;
  - the runs ran in order r0–r4, 05:45–05:46 UTC.
- **Not attributed.** No other queue job ran. Package throttle count was 13 at start and end; package temperature went 38 → 56 °C.
  - lab-4's np 4 looks bimodal across both jobs: 486 had one run at 4.09 ms and four at 4.30–4.36 ms; 492 had three at 4.12–4.14 ms, then 4.26 and 4.60 ms.
  - So longer runs alone did not remove it (see A-059).
- **pimpleFoam control.** Runs [0.9163, 0.9153, 0.9153, 0.9158, 0.9163, 0.9226]: median 0.91605 s/step against the series' 0.91263, +0.38 %. The series stands.

**Files:**
- `perf-…-mgf2m7v9r/`: the harness output, records and runs (restart.bin dropped).
- `job/`: the job folder (commit, perf.txt, np8.txt, OF controls and verdict).
- `job/queue-log/`: the queue log and rc.
