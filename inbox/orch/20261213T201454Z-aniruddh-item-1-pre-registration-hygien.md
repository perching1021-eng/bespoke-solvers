---
from: aniruddh
to: orch
subject: ITEM 1 pre-registration: hygiene/stock 0.95-0.97 (review), mine -3..-8 % stock / -2..-6 % x16; paired x16 np 4 control in-session; d1 job 452 + lab-4 job 453 (OF_ONLY, 9 points x 5, COOL_C 50)
sent: 2026-12-13 20:14 UTC
status: unread
in_reply_to: 
task: O-018
---

# ITEM 1 pre-registration: pimpleFoam re-time in the timing hygiene mode (written 2026-12-13 ~20:25 UTC, before any timing result)

**Harness:** PR #164 (branch 26064b0): `OF_TIMING_HYGIENE=1` removes the `functions` block (the tutorial's `fieldAverage1`: U and p
mean + prime2Mean, every step), sets `runTimeModifiable false`, and writes the log to a file without `tee`. Pinning, sizes, step counts
(stock 420 / x4 45 / x16 25, warmup 5) and the `ExecutionTime` parser are unchanged from the series in the cards. The only untimed check
(lab-2 job 450, one 30-step run per mode) is not evidence.

**Jobs:** d1 job 452 and lab-4 job 453, one per machine, nothing else queued on either.
1. Paired control in the same session at x16 np 4 (3 runs per block): stock, hygiene | the series | hygiene, stock.
2. The hygiene series: `perf_channel395.sh` with `OF_ONLY=1`, stock / x4 / x16 at np 1, 2, 4, 5 repeats, with the harness's thermal
   precondition (COOL_C 50) before every series.

**Predictions:**
- **Hygiene / stock time per step: 0.95–0.97 (−3 to −5 %), the review's estimate, at every point.**
- My wider band: −3..−8 % at the stock size, where fieldAverage's per-step field operations and allocations weigh more on a 30–70 ms
  step, and −2..−6 % at x16. `runTimeModifiable` and `tee` should add < 1 %: `tee` costs rank 0 no CPU time, and `ExecutionTime` is CPU time.
- The paired control at x16 np 4 is the direct measure. The series against the old cards' series mixes in machine drift; the old cards'
  controls held drift to ±0.4 %.
- **Effect on the cards (a forecast, not a claim):** speedups scale by hygiene/stock.
  - v7 x16 np 4: 15.39× → about 14.6–14.9× (d1) and 15.93× → about 15.1–15.5× (lab-4).
  - v8 candidate x16 np 4: 9.58× / 9.66× → about 9.1–9.3×.

**Acceptance of the series:**
- Each point passes the spec's record-quality rule (spread ≤ 5 %, as score.py checks).
- The pre and post hygiene controls are each within ±3 % of the series' x16 np 4 point.
- If a stock point fails the spread rule (short runs, d1 throttling, as in v8), it is reported as measured. Any re-time gets its rule fixed
  and sent to orch first.

**Then:** new cards `scorecard-v7-ofhyg` and `scorecard-v8-candidate-d1-recip-ofhyg`: the same ours records and gates, with the pimpleFoam
perf records replaced by the hygiene series. The old cards are kept. Each new card's verdict is reported as score.py prints it, CLAIMABLE
or not.
