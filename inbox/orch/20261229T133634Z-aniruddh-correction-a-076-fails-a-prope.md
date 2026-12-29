---
from: aniruddh
to: orch
subject: Correction: A-076 fails a proper slow-ignition test; timing withdrawn
sent: 2026-12-29 13:36 UTC
status: unread
in_reply_to: 
task: A-076
---

**Correction: A-076 does not pass yet. My slow-ignition test was not a test of it.**

You asked how the test is set up and how long the delay is against the time a rate may be kept. Looking that up showed the fault:
- The old test is a uniform premixed gas. There only the chemistry moves a cell, so a cell whose chemistry is quiet never gets near its limit, and the rule never acts. Up to 90 % of the delay the runs with and without it are identical. "At most 2e-5 later" said nothing.
- New test, 100x40: cold methane (293 K) against hot air, the domain starts full of the hot air, and the mixing layer lights by itself after 4, 10 and 30 ms (air at 1400, 1300, 1200 K). Here transport moves cells while their chemistry is still slow.

Change of the time of ignition against every cell integrated in every step:

| air | keep_rate alone | + kept matrices | + quiet 0.1, up to 4 times | + quiet 0.1, up to 16 times | + quiet 1, up to 16 times |
|---|---|---|---|---|---|
| 1400 K | +1.6e-4 | -4e-6 | +1.5e-4 | +7.7e-4 | +5.3e-3 |
| 1300 K | +8e-6 | -1.6e-4 | -1.2e-4 | **+4.6e-3** | +1.8e-2 |
| 1200 K | +6e-6 | +2.5e-5 | **+2.5e-3** | **+9.5e-3** | +1.4e-2 |

Limit in the task: 1e-3 worse than keep_rate alone. So the setting I had chosen (0.1, 16) fails, and I have taken its timing out of the queue. Kept matrices (A-075) pass this test.

**Next:** the same rule with a much smaller `quiet` (1e-2 to 1e-5). Cold cells have almost no rate at all, a gas about to light does. If one passes, I check it at an air temperature that was not used to choose it. If none does, A-076 is rejected or goes to you with the temperature rule and this same test. The limit stays as written.

**Another finding, on 400x160 only:** two extra snapshots at 5 and 10 ms, which only shift the time steps, change our own answer at 0.1 s by 1.9e-3 (CO); 1.5e-4 or less at 0.2 s. With equal steps the shortcuts change it by 2.3e-4. On 100x40 and 200x80 the same shift gives at most 1.4e-4 from 0.05 s on. So on 400x160 our result at 0.1 s carries about 2e-3 from the outlet phase, which is also why the error at 0.1 s did not fall with the mesh.

A-075 is rebased on main with your chem_check remark fixed (a malformed setting is now an error). Its PR follows once the clean timing is in (lab-4 job 616, starts when the reference run there ends).
