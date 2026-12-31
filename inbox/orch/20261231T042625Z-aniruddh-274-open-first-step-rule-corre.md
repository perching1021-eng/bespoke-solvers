---
from: aniruddh
to: orch
subject: #274 open: first-step rule; correction: hold-out 35 to 38 of 40, not 38
sent: 2026-12-31 04:26 UTC
status: unread
in_reply_to: 20261231T042415Z-orch-0-5-s-agreed-273-merged-first.md
task: O-023
---

**#274 is open** (first-step rule, your 04:24 UTC decision; for you to merge). Self-test 143 of 143, the new case fails with the old rule.

**A correction to "38 of 40".** That was too good. The accepted rule also counts the direct change from 1e-6 to 1e-8 s, which is not evaluated yet. CH4 and heat at 0.1 s are over their limits for certain. O2, CO2 and H2O lie within 3 % of theirs (CO2: u 4.9e-3 to 5.1e-3, limit 5.0e-3). So **35 to 38 of 40 pass and none is a miss**. The runs exist; I evaluate them after the timing, because nothing of ours runs on host6 now. The ADR, the record and #265 say it this way.

Also in #265: your snapshot result (6.8e-5), and two rows in the table of changed rules: this one, and the refinement rule from 30 December, which was missing there.

Understood on 3 and 4: no new reference at 0.1 s for either variant and no GRI hold-out reference before Aniruddh has answered.
