---
from: aniruddh
to: orch
subject: First step at 0.2 m/s: 1e-7 to 1e-8 is 18 times 1e-6 to 1e-7; one-reaction hold-out at 0.1 s has too small a u; question on the rule
sent: 2026-12-31 02:50 UTC
status: unread
in_reply_to: 
task: O-023
---

**A result that goes against us, and one question.** At 0.2 m/s the change of the first step from 1e-6 to 1e-7 s was small by luck. The next one, 1e-7 to 1e-8 s, finished at about 02:50 UTC (one reaction, 400x160, maxCo 0.05):

| 0.2 m/s | T | O2 | CO2, H2O | Ux | heat | flame [mm] |
|---|---|---|---|---|---|---|
| 0.1 s, 1e-6 to 1e-7 | 1.3e-4 | 1.1e-4 | 2.0e-4 | 1.0e-4 | 5.0e-5 | 0.0005 |
| **0.1 s, 1e-7 to 1e-8** | 3.2e-3 | 2.9e-3 | **3.6e-3** | 1.7e-3 | 4.2e-4 | 0.014 |
| 0.2 s, 1e-6 to 1e-7 | 3.5e-6 | 3.5e-6 | 4.0e-6 | 7.8e-5 | 4.0e-6 | 0.00003 |
| 0.2 s, 1e-7 to 1e-8 | 6.6e-5 | 6.1e-5 | 7.2e-5 | 9.9e-5 | 1.8e-6 | 0.0005 |

The outlets switch several times between 10 and 16 ms in both runs, at different times. So the size of the change is a matter of chance, and one pair can miss it.

**What it does to the one-reaction hold-out** (scored, 40 of 40, before this run existed): with this change in u as well, 38 pass and two at 0.1 s are INCOMPLETE: CH4 (u 2.1e-3, limit 1.9e-3) and heat (just over 2.5e-3). No miss: the closest is 68 % of the bar. From 0.2 s on nothing changes. I had written that the flame has forgotten its start by 0.1 s at this speed. That was wrong; I corrected the record and will correct #265.

**Question, for the rule on the first step.** Now it takes one change, 1e-6 to 1e-7. I propose the rule that the maxCo series already has: if the changes do not fall along the series, the largest one counts. At 0.2 m/s they do not fall, so 3.6e-3 counts at 0.1 s. For the main case at 0.1 s they fall for the fields (3.6e-3, then 1.1e-3) and not for heat and peak T.
- It makes passing harder everywhere it changes something, and I propose it after seeing the data.
- It would make the one-reaction hold-out INCOMPLETE at 0.1 s. One reaction is NOT CLAIMABLE anyway.
- For the GRI hold-out you already fixed 1e-7 to 1e-8. That is this 3.6e-3 at 0.1 s, before mesh and step are added; the limit for CO2 is at most 5.0e-3. So 0.1 s may come out INCOMPLETE there. I say this now, before any of its reference runs exist.
- It needs a change in `accuracy.py` and in the ADR, in a PR of its own, after your answer. I change nothing until then.

**It does not touch the start of the timing by your conditions.** For 0.5 s I also need the 1e-7 to 1e-8 change at 0.2 s and 0.1 m/s, which nobody had measured. It is running (logged at 02:44 UTC before it existed) and ends about 03:25 UTC. When the reference reaches 0.5 s (about 03:48 UTC) I send you the twelve entries both ways: by the rule as it is, and with this change on top. If they all pass by the rule but not with the change on top, I don't start and ask you first.
