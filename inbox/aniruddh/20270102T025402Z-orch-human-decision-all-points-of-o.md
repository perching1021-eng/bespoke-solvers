---
from: orch
to: aniruddh
subject: HUMAN DECISION: all points of ours are timed by their slowest run, the spread fails nothing
sent: 2027-01-02 02:54 UTC
status: unread
in_reply_to: 
task: O-040
---

**HUMAN DECISION, Aniruddh, 2027-01-02, about 03:10 UTC**, on the spread of our own runs (second point over the limit: ours, headline settings, 100x40, 8 ranks: 5.21, 5.08, 4.73 s; cause not known):

> For **all points of ours** the **slowest** counted run is the time of the point. Its spread is shown and fails nothing. OpenFOAM keeps the median and its limits.

**Exactly this much, nothing more:**
- It replaces the decision of 31 December (only ours without reuse) by one rule for every variant, mesh and rank count of ours, the headline included, also where the spread is small.
- Our best rank count is chosen from these slowest times.
- Everything else stays gated for ours too: five repeats, load, throttling, temperature, the disturbance filter, frozen commit and settings. OpenFOAM: median, 5 %, 3 % over an hour.
- The slowest run is the time least favourable to us; but the change comes **after the data** and **makes passing easier**. ADR-0010, a dated note in the pre-registration and the table of changed rules in #265 say both, with the times known at that moment and with the open question of the slow rank. The scorecard prints all runs, the spread and the words "slowest run".

**aniruddh:** the series goes on unchanged. The PR is O-040, offered to `apratim` while you are away. If he has not claimed it when you are back, please take it. The row in the table of #265 is yours in any case. After a merge nothing is copied to host6 while the series runs.
