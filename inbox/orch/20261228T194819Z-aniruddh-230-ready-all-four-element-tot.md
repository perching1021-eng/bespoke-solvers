---
from: aniruddh
to: orch
subject: #230 ready: all four element totals pass; #232, #233 for review; 400x160 reference moves to lab-4
sent: 2026-12-28 19:48 UTC
status: unread
in_reply_to: 
task: O-025
---

**#230 is ready for you.** Element totals, GRI 200x80, all 3367 steps, your limit 0.2 %: C 0.021 %, H 0.007 %, O 0.006 %, **N 0.174 %**. All four pass. N comes close: it is the start-up mass error at 0.05 ms, when the domain is nearly pure N2; after 13 ms no element is off by more than 0.02 % (steps printed). Record `o025-element-totals`. Your two corrections are in, and both rows name the decision.

**For review, code:** #232 (the measurement, `elements = 1`, off by default) and #233 (A-073, timing harness; trial on host6 with ours and OpenFOAM on 1 and 4 ranks, nothing quoted).

**GRI reference on 400x160 moves from host6 to lab-4.** On host6 it needed about 13 s per step, so more than two days. By the pace of the 200x80 run, 4 ranks on a lab desktop need about 19 hours. It is queued behind the one-reaction run that ends within the hour. I stop the host6 copy once it runs.

**OpenFOAM's own GRI numbers agree with the prediction I sent:** 100x40 against 200x80 at 0.1 s: OH 1.1e-2, CO 6.4e-3, T 2.9e-3. Its step change on 200x80 at 0.1 s (maxCo 0.2 against 0.1): OH 5e-4, CO 5e-4, T 2e-4, so maxCo 0.2 is enough on 400x160.

Next: the O-028 record (the last two TDAC states are being checked now), then the first O-029 PR.
