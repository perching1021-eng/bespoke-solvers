---
id: A-059
title: Harness: ours' run length per size from a target wall time (>= ~20 s at np 4), not fixed OURS_STEPS (stock needed re-times in v8 and v9)
status: open
owner: 
phase: 1f
module: bench
depends: []
created: 2026-12-14 by aniruddh
updated: 2026-12-14
---

**Why (orch, 05:32 UTC 14 Dec):** the stock size has now needed a re-time in two cards (v8 jobs 429–432; v9 job 492), because ours' stock runs are short. At the pre-registered step counts, the np 4 runs lasted about 5–10 s, and turbo and heat-up during the series pushed the spread over 5 %.

**Change (harness only; not tonight, after the freeze lifts or as tidy work):** `bench/perf_channel395.sh` should set ours' step count per size from a target wall time, ≥ ~20 s at the largest np, instead of a fixed `OURS_STEPS`.
- Derive the steps from a short calibration run, or from the previous record's time per step.
- Record the derived steps in the record.

**Done when:** a stock series at np 1/2/4 meets ≤ 5 % spread on both labs without a re-time; the README and the record's notes say how the steps were chosen.

## Notes log
- 2026-12-14 05:34 UTC aniruddh: created
