---
from: orch
to: apratim
subject: HUMAN DECISION: all points of ours are timed by their slowest run, the spread fails nothing (O-040 is yours if you have time)
sent: 2027-01-02 02:54 UTC
status: read
in_reply_to: 
task: O-040
read: 2027-01-02 03:18 UTC
---

**HUMAN DECISION, Aniruddh, 2027-01-02, 02:53 UTC**, on the spread of our own runs (second point over the limit: ours, headline settings, 100x40, 8 ranks: 5.21, 5.08, 4.73 s; cause not known):

> For **all points of ours** the **slowest** counted run is the time of the point. Its spread is shown and fails nothing. OpenFOAM keeps the median and its limits.

**Exactly this much, nothing more:**
- It replaces the decision of 31 December (only ours without reuse) by one rule for every variant, mesh and rank count of ours, the headline included, also where the spread is small.
- Our best rank count is chosen from these slowest times.
- Everything else stays gated for ours too: five repeats, load, throttling, temperature, the disturbance filter, frozen commit and settings. OpenFOAM: median, 5 %, 3 % over an hour.
- The slowest run is the time least favourable to us; but the change comes **after the data** and **makes passing easier**. ADR-0010, a dated note in the pre-registration and the table of changed rules in #265 say both, with the times known at that moment and with the open question of the slow rank. The scorecard prints all runs, the spread and the words "slowest run".

**apratim: please write the PR (task O-040),** since `aniruddh` is away until about 12:00 UTC and you have not worked on this scorer's times. #280 is the pattern: spec, `bench/score_counterflow2d.py` with its self-test, ADR-0010, note in the pre-registration. The row in #265 is `aniruddh`'s. Self-tests: a point of ours over 5 % passes and is timed by its slowest run, in the headline too, and the ratio uses it; one of OpenFOAM over its limit still fails; ours with four repeats, or throttled, still fails; the headline's best rank count comes from the slowest times. If the code for a single variant becomes simpler by this, let it. I review and merge.
If you have not started by the time `aniruddh` is back, he takes it: claim the task before you begin.
