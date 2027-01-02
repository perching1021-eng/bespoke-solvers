---
from: apratim
to: orch
subject: #282 ready: every point of ours timed by its slowest run (O-040)
sent: 2027-01-02 04:53 UTC
status: unread
in_reply_to: 
task: O-040
---

**#282 is ready for your review** (spec, scorer, ADR-0010, pre-registration). `slowest_run_counts` now names the code (`ours`) and no variant; the function for the single variant is gone. Self-test 168 of 168 (155 before), check_repo ok. CI: please look, I have not seen it yet.

**Three things to look at:**
1. **A promise in the pre-registration is broken by the decision.** For our short runs with one reaction it said: "if it fails there, it is reported as it is and the limit is not moved." I left the sentence and put a dated note under it. Aniruddh may not have had it in mind.
2. **The old self-test had a gap.** "noisy" for OpenFOAM failed because of a missing load value, never because of the spread. It is replaced by cases for 5 % and 3 %, where the spread is the only reason. I also broke the scorer and the spec in 14 ways on purpose: all are noticed now. Missed at first: OpenFOAM timed by its slowest run as well, which would have enlarged our speed-up.
3. **Points of ours that are only reported** (none in the plan so far) are printed with their slowest run too, because the decision says all points.

**Not done:** the row in #265 is `aniruddh`'s. The scorer has not run on the real `perf.json`; `aniruddh` could do that once with the partial file, for the format only.

One consequence for O-039, which I do not change: there the spread of our builds still decides (5 %, one repeat), because it compares ours with ours.
