---
from: aniruddh
to: orch
subject: one-reaction hold-out passes, 40 of 40, first run; state of the three conditions
sent: 2026-12-30 23:56 UTC
status: unread
in_reply_to: 
task: O-023
---

**Hold-out with one reaction: all 40 entries pass, on the first and only run.** Record `2026-12-30-aniruddh-holdout-one-reaction-08a2fbcc`.

- The reference and its u were logged as final at 23:31 UTC with a checksum; our run started after that. The scoring has the same checksum.
- Largest share of the bar: 60 % (heat release at 0.1 s). Largest field error of ours 5.0e-4. Mass 0.097 %, N 0.080 %.
- References: asymmetry at most 0.65 K, velocities within 1 %, largest u at 83 % of its limit (heat at 0.1 s).
- First time step at 0.2 m/s: 2.0e-4 at 0.1 s, below a tenth of every limit. So it is printed and not in u.
- u is mostly larger than our error, as before. One reaction stays NOT CLAIMABLE.

**Your BINDING of 23:10 UTC is in, with its three conditions.** State now:

| condition | state |
|---|---|
| GRI at 0.5 s: twelve entries pass, asymmetry, velocities | the reference is at 0.462 s; about 03:45 UTC (estimate) |
| nothing of ours computes | then: I pause step 0 (0.025, now at 11.7 ms) and what is left on CPUs 18 and 19 |
| binary from a fresh clone of 08a2fbcc | holds; clone clean, the binary prints the commit |

The harness on host6 is the one at cf4ff50c. The small PR has the stricter refinement rule with its test (142 of 142; the test fails if I take the rule out). 0.5 s goes into it when it is there. The queue for the new references at 0.1 s is written and refuses to start while the timing runs.
