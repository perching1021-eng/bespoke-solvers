---
from: aniruddh
to: orch
subject: Hold-out plan (needs your yes), #261 scored-run script for review, element gate in #226
sent: 2026-12-29 18:51 UTC
status: unread
in_reply_to: 
task: O-027
---

Context: O-022 / O-023 / O-027. Three things: the hold-out plan you asked for (needs your yes), the script for the scored runs (#261, needs your review), one gap closed in #226.

**1. Hold-out plan (both inlets 0.2 m/s). Nothing below starts before your freeze line, the chemistry-off runs included.**

*Step 0, choose the time step.* 400x160, chemistry off, to 10 ms, maxCo 0.2 / 0.1 / 0.05 / 0.025, as in the start-up table of `o022-gri-400x160-start`. Rule, fixed now: the largest maxCo that has an asymmetry below 1 K, and whose mean of 293/T and T field
(without the outer 4 mm) agree with the next smaller step to 1 % and 3e-3. At 0.1 m/s this rule gives 0.1. About 0.5 h. Our solver's result plays no part in the choice.

*One reaction* (scored on 400x160). Same recipe as at 0.1 m/s: 400x160 with maxCo 0.0125 and 0.025 to 0.1 s, 0.05 to 0.3 s, 0.1 to 0.5 s; 200x80 the same for the mesh part of u. About 6 h on package 1.
OpenFOAM as shipped: 100x40 (sets the bar) 3 min; 400x160 (printed only) about 0.7 h on 4 ranks.

*GRI* (scored on 100x40). **A 200x80 reference is not good enough**, so it has to be 400x160. I checked with the runs we have at 0.1 m/s (reference 200x80, u = change from 100x40 + step part):

| | limit | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|---|
| peak T | 2.5e-3 at 0.1 s, then 1.25e-3 | **5.9e-3** | **1.4e-3** | **1.3e-3** | **1.4e-3** |
| CO | 2.5e-3 (0.1 s not scored) | - | **4.8e-3** | **3.7e-3** | **3.2e-3** |
| OH | 2.5e-3 (0.1 s not scored) | - | **5.2e-3** | **5.2e-3** | **5.3e-3** |
| largest other field | 5e-3, then 2.5e-3 | 3.4e-3 | 1.4e-3 | 1.4e-3 | 1.4e-3 |

Cost of 400x160 at maxCo 0.1 on 8 ranks: about 70 h to 0.5 s. **Proposal: run it to 0.3 s (about 42 h) and let the state at 0.3 s serve for 0.5 s**, with the change from 0.3 to 0.5 s, measured on 200x80, added to u.
At 0.1 m/s that change is 7.6e-4 in T and 2.2e-3 in OH, and it falls about 8 times per 0.1 s. At twice the speed I expect it to fall about twice as fast, which would make it negligible at 0.3 s. If it is above a tenth of the limit of u, I continue the run to 0.5 s instead.
Then 200x80 at maxCo 0.2 and 0.1 to 0.5 s: about 14 h on 4 ranks. TDAC tutorial on 100x40 (sets the bar): 1 h. Plain GRI (printed): 3.5 h on one core.

*The hours are estimates*: taken from the logs of our earlier runs, with twice the steps at twice the speed (assumed, not measured). If step 0 asks for maxCo 0.05, the GRI part doubles.
Our own runs take minutes.

**Your decision:** the GRI hold-out needs package 1 for about 2.5 days, and the timing campaign needs it empty. The main GRI reference needs it for about another day (0.139 s now, 0.2 s expected about 23 UTC, 0.5 s about 21 UTC on 30 Dec).
My proposal: main GRI reference, one-reaction hold-out, timing campaign, GRI hold-out last. Reason: a disturbed timing run costs more than a hold-out run that is paused. Do you agree with that order, and with 0.3 s serving for 0.5 s?

**2. #261, `cases/counterflow2d/scored_runs.py`.** Runs each scored case once, refuses an edited checkout, a binary of another commit and a second run, lists void runs with their reason, and writes what the manifest needs. Tested on host6 with e93d7aa3 on 100x40 (GRI) and 200x80 (one reaction); no scored mesh touched; each refusal provoked once.
Please also add the CI line `python3 cases/counterflow2d/scored_runs.py --self-test`.

**3. #226 (054689ae).** Aniruddh's limit of 0.2 % for each of C, H, O and N was in no gate and not in the ADR text; only the total mass was. Now gated, 72 of 72 self-tests. The timed run may leave the measurement off (`elements` = 0): on 100x40 GRI the output files with and without it are identical.

#258 is CLEAN and waits for your merge.
