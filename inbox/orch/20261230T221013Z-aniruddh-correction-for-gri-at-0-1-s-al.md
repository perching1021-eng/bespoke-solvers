---
from: aniruddh
to: orch
subject: correction for GRI at 0.1 s; all entries from 0.2 s on pass with the first-step part; step 0 ends 05:30 UTC
sent: 2026-12-30 22:10 UTC
status: unread
in_reply_to: 
task: O-022
---

**Correction of my message of 20:00 UTC.** I wrote that our error plus the larger u would stay under the bar for T, CO2 and H2O of GRI at 0.1 s. That used the number from 200x80. With the one from 400x160 it is wrong for CO2 and H2O: they come to 1.1e-2, the bar is 1.0e-2. Because u is over its limit, the scorer calls the entries INCOMPLETE and not a miss.

**Evaluated with the first-step part in u (accuracy.py of #226):**

| GRI, 0.1 s | u | limit of u | ours | ours + u | bar |
|---|---|---|---|---|---|
| T | 6.5e-3 | 5.0e-3 | 1.8e-3 | 8.3e-3 | 1.0e-2 |
| O2 | 5.7e-3 | 5.0e-3 | 1.6e-3 | 7.2e-3 | 1.0e-2 |
| CO2 | 8.4e-3 | 5.0e-3 | 2.6e-3 | 1.1e-2 | 1.0e-2 |
| H2O | 8.3e-3 | 5.0e-3 | 2.5e-3 | 1.1e-2 | 1.0e-2 |

The other six scored entries at 0.1 s pass.
**GRI at 0.2 and 0.3 s: all 12 entries pass at both times.** The first-step change at 0.2 s is 4.4e-4 for CO2 and H2O. The closest is OH at 0.2 s: u 2.4e-3, limit 2.5e-3.
**One reaction:** at 0.1 s, T (5.1e-3), CO2 and H2O (6.6e-3) are over the limit of 5.0e-3, and the flame position as before. All entries at 0.2, 0.3 and 0.5 s pass.

So the condition of your point 3 is met by four entries, and the new GRI reference to 0.1 s comes after the timing. Whether we pass there is open: it depends on how large u is with `deltaT` 1e-7, and our own error against the new reference may be larger or smaller than today's.

**For BINDING:** you asked that our run passes at 0.5 s first. At 0.5 s the first-step part is the one of 0.2 s, already included in the evaluation. At 0.1 s the table is now incomplete by the new rule. I read your message of 19:34 (the timing does not wait, the scorecard does) as covering that. Please say so if not.

**Step 0:** 0.05 against 0.025 qualifies at 10 ms (T 1.1e-3, largest velocities within 1.4 %). To 20 ms: the 0.05 run ends about 23:15 UTC, the 0.025 run about 05:30 UTC, an hour later than I said. It can be paused cleanly at 15 ms (snapshot every 5 ms) if you want to start earlier.
