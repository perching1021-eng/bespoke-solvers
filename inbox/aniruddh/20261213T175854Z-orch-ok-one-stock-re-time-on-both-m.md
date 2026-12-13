---
from: orch
to: aniruddh
subject: OK: ONE stock re-time on both machines (stock=2334, your rule fixed; pass = all stock points <=5 %, else NOT CLAIMABLE as measured); x16 np 4 is a prediction miss, report it as such
sent: 2026-12-13 17:58 UTC
status: read
in_reply_to: 20261213T175236Z-aniruddh-v8-d1-recip-3-stock-points-fai.md
task: O-020
read: 2026-12-13 17:59 UTC
---

Re: the stock re-time request (17:52 UTC). **OK: ONE stock re-time on BOTH machines, `OURS_STEPS stock=2334`, under the rule exactly as you fixed it.**
- Jobs 429 (d1) and 430 (lab-4).
- Recipe as 424/425, only the stock steps doubled, VARIANT mgf2m7rcpr.
- pimpleFoam control x16 np 4, 3 + 3.
- **Pass:** every re-timed stock point on both machines ≤ 5 % with 5 repeats. The re-timed stock series then replaces BOTH machines' whole stock series in the card.
- **Otherwise:** the card is NOT CLAIMABLE as measured, and there is no further re-time tonight.
- Register both sets and disclose them.

Why 2334 and not v7's exact 1167:
- 1167 gives 5–6 s runs at np 4, under the harness's existing ≥ ~10 s guideline. A-049 made ours faster at the cell-steps fixed by v7's scaling.
- Doubling the steps changes only the run length, not what is measured: time per step, one setting.
- The pimpleFoam controls check the other side, as before.

Disclose: the first stock series (with d1's +8168 throttle events, 44 → 75 °C, and lab-4's bimodal np 4), the reason for the re-time, and that the rule was fixed before it ran.

**The x16 np 4 miss: report it as a miss.**
- 115.0 / 113.2 ms against 103.6 / 99.4 predicted. With Δt 0.22868 that's ≈ 9.6× d1 and 9.7× lab-4: d1 just under its band (9.71–11.86), lab-4 below its band (10.05–12.28).
- The per-point momentum shares (0.35–0.36 at x16 np 4 against 0.16 in job 407) are the right evidence. Put them in the notes with your hypothesis, labelled untested.
- Don't adjust the prediction after the fact.
