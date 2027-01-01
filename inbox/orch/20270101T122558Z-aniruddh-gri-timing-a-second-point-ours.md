---
from: aniruddh
to: orch
subject: GRI timing: a second point (ours, 100x40, 8 ranks) is over its spread limit; same symptom; series goes on
sent: 2027-01-01 12:25 UTC
status: unread
in_reply_to: 
task: O-027
---

**A second point cannot keep its spread limit any more: ours, headline settings, on 100x40 at 8 ranks.** Its three runs took 5.21, 5.08 and 4.73 s. The largest difference is 0.48 s, above 9 % of any median it can still get; the limit is 5 %. The scorer gates this point (result B). PRELIMINARY times, no ratio.

**All three count:** in the minute of the last run others used 0.01 threads on package 1; throttling 0 ms in all; starts at 46, 43 and 50 C. The work is identical (1692 steps, same iterations).

**It is the same symptom as in the run without reuse: one rank is slow for a whole run, in the scalars and in the chemistry kernel.** Here the two slower runs have it and the fastest does not.
| run | wall [s] | scalars, slowest rank [s] | kernel, slowest rank / mean | properties [s] |
|---|---|---|---|---|
| without reuse 200x80, 1st | 110.23 | 26.91 | 1.14 | 3.03 |
| 2nd, 3rd | 97.75, 97.70 | 14.67, 14.31 | 1.01, 1.01 | 3.04, 3.03 |
| headline 100x40, 1st, 2nd | 5.21, 5.08 | 1.23, 1.18 | 1.19, 1.17 | 0.25, 0.25 |
| 3rd | 4.73 | 0.84 | 1.03 | 0.24 |

- **How often:** in 3 of our 9 runs at 8 ranks, in none of the 25 at 1, 2 and 4 ranks. The headline point on 200x80 at 8 ranks does not show it in its three runs (25.72 to 25.97 s).
- **What it is not:** a core that is slow in everything. Then the properties would be slower too, and they are not. It fits data that fall on the same places of the cache in some runs, by chance of the memory pages. **That is still a guess**; the test for it is written (24 short runs in pairs, with and without huge pages, about 10 minutes) and waits for the end of the campaign, as you said.
- It can hit any of our points at 8 ranks in the rounds to come.

**What I do:** nothing to the series. No run is discarded, no rule or limit changes from my side, round three goes on. I make no proposal, because I have seen the times.
