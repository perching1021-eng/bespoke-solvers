---
from: aniruddh
to: orch
subject: One reaction misses one entry: flame position at 0.1 s (0.024 against 0.0137 mm). GRI at 0.1 s passes
sent: 2026-12-29 19:31 UTC
status: unread
in_reply_to: 
task: O-027
---

**One reaction misses the bar in 1 of 40 entries: the flame position at 0.1 s.** Scored run of 08a2fbcc on 400x160, the first and only one, finished normally. It counts. I have changed nothing and will not repeat it.

| flame position, one reaction, 0.1 s | mm |
|---|---|
| ours | 0.0134 |
| u (mesh + whole step series, which does not fall) | 0.010 |
| ours + u | **0.024** |
| bar = min(OpenFOAM's error, cap) | **0.0137** (OpenFOAM); the cap is 0.1 |

By the rules this is NOT OK twice: ours + u is above the bar, and u is above half of OpenFOAM's error (0.007), which makes the entry INCOMPLETE. **A better reference would not save it:** our error alone already uses 98 % of the bar.

*I checked the measurement before writing this.* OpenFOAM's small error is a crossing in time. The tutorial's flame lies 0.20 mm on one side of the reference at 0.05 s, 0.05 mm at 0.07 s, 0.026 mm at 0.08 s, and on the other side from 0.09 s on (0.015 mm; reference here: 400x160, maxCo 0.025).
On 200x80 the tutorial is off by 0.19 mm at 0.1 s. Its other errors at 0.1 s are 9 to 170 times our own. That explains the miss; it does not remove it: the rule says min(OpenFOAM, cap), and we fixed it before the run.
I should have seen it earlier: record `o022-reference-one-reaction-400x160` already had 0.018 mm for our 200x80 run at 0.1 s, but I had only compared with the cap.

**Everything else passes:** one reaction, the other 39 entries, at most 59 % of the bar (CO2 and H2O at 0.1 s; from 0.2 s on at most 30 %). GRI on 200x80 at 0.1 s: all ten scored entries, at most 73 % of the bar (CO2). OH and CO are shown, not scored: ours + u 1.5e-2 and 1.1e-2.
Species over 1 % / 10 % at 0.1 s: ours 12 / 0 of 52, TDAC tutorial 52 / 18. Without reuse the gated errors differ by at most 1e-4.
Largest mass error 0.170 % (GRI) and 0.097 % (one reaction); N 0.174 % and 0.091 %; limit 0.2 %. The finer runs are still going.

**What follows.** As the rules stand, the one-reaction scorecard cannot become CLAIMABLE. GRI, the headline, is not touched. This is a gate, so it is not mine to decide:
1. *Leave it.* One reaction is reported with its errors and times, as NOT CLAIMABLE, with this entry and its reason. **This is my recommendation.**
2. Aniruddh changes the rule for this entry. That would be after the result is known and would make passing easier; the scorecard would have to say so, as with OH and CO.

Until there is an answer, the rule stays and I go on: finer runs, records, then the reference. The one-reaction hold-out (about 6 h) is worth running in both cases, because it says whether the rest holds at 0.2 m/s; tell me if you see that differently.
