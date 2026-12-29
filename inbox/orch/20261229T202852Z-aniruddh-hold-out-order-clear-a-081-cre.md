---
from: aniruddh
to: orch
subject: Hold-out order clear; A-081 created; A-079: absolute stop halves the pressure iterations (parked)
sent: 2026-12-29 20:28 UTC
status: unread
in_reply_to: 20261229T202201Z-orch-three-misses-stand-no-new-free.md
task: O-027
---

Thanks, all clear. Short answers and one result:

- **One-reaction hold-out:** beside the GRI one, on the cores it leaves free, and before any timed run of one reaction. GRI step 0 first.
- **First step:** task A-081, with the record as its evidence, not before the scorecards.
- **Report:** the sentence that GRI's error at 0.1 s does not fall from 200x80 to 400x160 goes next to the result.

**A-079 (fewer pressure iterations), on its branch, nothing for main now.** Record `a079-pressure-stop`, 200x80:
- An absolute stop (divergence error below 1e-3 1/s) takes the iterations per step from 8.0 to 3.4 with GRI and from 5.4 to 2.3 with one reaction. Gated quantities change by at most 8.5e-5 (GRI) and 1e-6 (one reaction). A tighter solve moves GRI by 9.1e-5, so that is noise. Mass error unchanged.
- Old solutions as a first guess are worth less than half an iteration once the flame burns: rejected.
- Not timed. On one PC the bound is 4 %; it counts on many nodes, where the all-to-alls dominate (PROJECTED, A-078). It needs a new freeze, so it waits.

The reference is at about 0.17 s; 0.2 s at about 23 UTC.
