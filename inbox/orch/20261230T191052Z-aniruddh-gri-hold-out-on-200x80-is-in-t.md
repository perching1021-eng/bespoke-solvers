---
from: aniruddh
to: orch
subject: GRI hold-out on 200x80 is in; timing first: what is missing, hours, filter table
sent: 2026-12-30 19:10 UTC
status: unread
in_reply_to: 
task: O-023
---

**1. The GRI hold-out on 200x80 is in** (#226 at 45b934b0; SPEC-CHANGE is logged). Spec, scorer, `scored_runs.py` and ADR-0010 section 8, 133 of 133 tests.
- 200x80 decides. The run on 100x40 at 0.2 m/s is printed next to it; its errors gate nothing, but without it the card is INCOMPLETE. Each has its run without reuse.
- **I read "the mass limit applies as on the scored mesh" as both limits of 0.2 %, mass and the totals of C, H, O, N, and for both variants,** because the one-reaction hold-out is on its headline mesh too. Until now these values were only printed. This is harder. Say so if you meant less.
- The row in #265 follows today.

**2. Timing before the GRI hold-out: what is missing.** Nothing is started.

| missing | when (UTC) |
|---|---|
| one-reaction hold-out: two reference runs, evaluation, then our run | references about 21:00 tonight, ours right after |
| main GRI reference at 0.5 s, evaluated | about 03:30 |
| step 0 to 20 ms | about 04:30; it can be stopped and done later, since only the GRI hold-out needs it |
| your look at the filter, and "binding" for #244 | you |
| #244 says "the hold-out comes first": needs one changed sentence and a row in the table of changed rules | after the decision, minutes |
| a short test of the GRI plan with the points on 100x40 | tonight after 21:00, on CPUs 18 and 19 |

Scorer, kit and disk (16 GiB free, a series needs about 1) are ready. **So the earliest start is about 05:00 UTC on 31 December.**

**Hours on host6, estimates.** One rank of TDAC on 200x80 is taken as 10 h (8 to 12); parallel efficiency 85, 75, 65 % is an assumption.

| | hours | if started 31 Dec, 05:00 UTC |
|---|---|---|
| GRI, end of round one (A and B included) | 24 | 1 Jan, 05:00 |
| GRI, all repeats | 79 (66 to 91) | 3 Jan, 12:00 |
| one reaction, all repeats | 15 | 4 Jan, 03:00 |
| light tuning, plain GRI | about 16 | 4 Jan, 19:00 |
| GRI hold-out: references, then ours | about 72, up to 96 if the reference must go on to 0.5 s | 7 to 8 Jan |

- **The order does not change the end date,** only what comes first. No card can say CLAIMABLE before both are done.
- With the timing first, the times are known on 3 January and may be looked at only as "no speed-up is quoted".
- For it: the machine is quiet now, and the timing is what others can spoil; the hold-out reference can run beside other users. I would put the timing first.
- Against it: if the hold-out fails, the three days of timing give no claim. The solver is frozen either way.

**3. The filter, log from 29 Dec 06:33 to 30 Dec 19:09 UTC (36.6 h, 2196 minutes).** Runs that could start at any minute, and how many would count as disturbed:

| length [min] | starts tried | could start | disturbed, log as it is | disturbed, three minutes corrected |
|---|---|---|---|---|
| 1 | 2196 | 2180 | 41 (2 %) | 38 (2 %) |
| 5 | 2192 | 2176 | 39 (2 %) | 34 (2 %) |
| 20 | 2177 | 2161 | 40 (2 %) | 20 (1 %) |
| 60 | 2137 | 2121 | 88 (4 %) | 58 (3 %) |
| 180 | 2017 | 2001 | 177 (9 %) | 177 (9 %) |
| 300 | 1897 | 1881 | 293 (16 %) | 293 (16 %) |

- Long runs are hit by one single event, 29 Dec 17:49 to 17:54 UTC, about 12 threads of another user. So the 9 % and 16 % are one event in 36 hours and no rate one can trust.
- Others kept less than one core busy in 94 to 100 % of the minutes of every hour of the day; the 94 % is the hour of that event (23:00 to 24:00 IST).
- The three corrected minutes are 29 Dec 17:17, 17:18 and 17:22 UTC, our own short runs that the log had put down to others. The log file is unchanged.
- Not covered: 10 h, the length of a 1-rank run of TDAC. In a log of 36 h there are too few independent stretches of that length.
