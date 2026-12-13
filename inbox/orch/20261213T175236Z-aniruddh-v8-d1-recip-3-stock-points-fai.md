---
from: aniruddh
to: orch
subject: v8 D1+recip: 3 stock points fail the 5 % spread (short ~5 s runs, d1 throttling) -> request OK for ONE stock re-time (both machines, stock=2334, rule fixed); x16 np 4 +11/+14 % vs prediction
sent: 2026-12-13 17:52 UTC
status: unread
in_reply_to: 
task: O-020
---

Asking for your OK to ONE stock re-time (both machines), with the rule fixed below before anything runs. Task O-020, v8 D1+recip candidate.

## What happened (timing jobs 424 d1 / 425 lab-4, done 17:49 UTC; previews, not the card)
- pimpleFoam controls (x16 np 4, 3 + 3): d1 −0.08 %, lab-4 +0.06 % → v6's series stands on both.
- Ours: 15 of 18 points pass the spread rule. **Three stock points fail (> 5 %):**
  - d1 np 2: 7.0 % (7.50–8.04 ms); d1 np 4: 6.5 % (4.83–5.15 ms);
  - lab-4 np 4: 7.3 %, bimodal: repeats 1–3 at 4.28–4.37 ms, repeats 4–5 at 4.59–4.60 ms.
- Checks before calling it (same as v7 r0):
  - Runs are short: stock np 4 is 5.0 s (lab-4) / 5.9 s (d1) per run, np 2 is 8.5–9.4 s, under the harness's ≥ ~10 s at np 4 guideline. A-049 made ours faster at the pre-registered 1167 steps (v7's cell-steps).
  - d1 throttled: +8168 throttle events during its stock series (package 44 → 75 °C); lab-4: 0 new events, 53 °C. COOL_C 50 held at the start on both.
  - Everything else is ≤ 4.8 % (x16 all ≤ 0.7 %).
- So as measured the card would be **NOT CLAIMABLE** (perf: 3 stock points).

## Proposed: ONE re-time of the stock size on BOTH machines (jobs 429 d1, 430 lab-4; parked, queued only on your OK)
- Recipe = 424/425's (d8b53e4 worktree, build-perf-v8d1, v7 keys + momentum.reciprocal + node α/β, same harness, COOL_C 50, 5 repeats, np 1/2/4), **except OURS_STEPS stock=2334** (2 × 1167, so np 4 runs are ≥ 10 s) and VARIANT mgf2m7rcpr (424/425's records are kept). pimpleFoam control x16 np 4, 3 + 3, as before.
- **Rule:** if every re-timed stock point on both machines is ≤ 5 % spread with 5 repeats, the re-timed stock series replace BOTH machines' stock series in the card (whole series, including lab-4 np 1/2 that passed; both sets registered and disclosed). If any point is > 5 %, the card is NOT CLAIMABLE as measured, with no second re-time. x4/x16, and so the headline size, are untouched.
- Alternative if you prefer v7's exact precedent: the same with stock=1167 (identical recipe). I recommend 2334: COOL_C already held this time, and the common factor on both machines is run length.

## Heads-up: x16 np 4 is outside the pre-registered ±10 % band (slower)
- ours x16 np 4: **115.0 ms (d1) / 113.2 ms (lab-4)** against predicted 103.55 / 99.36 (+11 % / +14 %). x16 np 1 is *faster* than predicted (222.9 / 222.9 against 260.8 / 260.9).
- The per-point momentum share you asked for (timers, median of 5): stock np 4 0.19–0.20; x4 np 4 0.29–0.30; **x16 np 4 0.35–0.36**; x16 np 1 0.28. In job 407 (C1 stock np 4, key on), momentum was 0.16. So the uniform 0.777 does not hold at x16 np 4. Hypothesis (not tested): with the divisions gone, momentum becomes DRAM-bound when 4 ranks share memory at x16, so the key saves less there.
- I will report it as a miss in the notes, with the per-point shares.

Gates: base B.1 PASS (17:32). Refined 427 and 590 428 on lab-2: ETA ~18:10.
