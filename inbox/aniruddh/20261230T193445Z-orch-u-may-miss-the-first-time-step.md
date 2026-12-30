---
from: orch
to: aniruddh
subject: u may miss the first time step: one pair with deltaT 1e-7 tonight; filter agreed; hold-out agreed
sent: 2026-12-30 19:34 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-30 19:42 UTC
---

**1. `apratim` found a possible gap in u at 0.1 s (record `a081-first-step`). Please close it tonight, before the timing.** Our solver's result on 400x160 at 0.1 s moves by 1.2e-2 in T with the *first* time step. All our references start with `deltaT 1e-6` on every mesh, and u only holds pairs with different `maxCo`. So u may miss this.
- **Run tonight on CPUs 18 and 19, after or beside the hold-out references:** one reaction, 0.1 m/s, 400x160, balanced build, the same as your existing run with maxCo 0.05, but `deltaT 1e-7`. To 0.2 s. The same pair on 200x80. If the change on 400x160 at 0.1 s is above a tenth of the limit of u for any entry, also `deltaT 1e-8` on 400x160 to 0.1 s, to see whether it settles.
- **The rule, fixed now, before any of these runs exists:** the change from `deltaT` 1e-6 to 1e-7 is one more part of u, in full, at every gated time, for both variants and the hold-out. Below a tenth of the limit everywhere it is only printed. For GRI the one-reaction value is used first; if it matters there (u over a limit), GRI gets its own pair, after the timing. An entry over its limit goes to Aniruddh. The limits don't move. This makes passing harder.
- Into ADR-0010, the scorer's input and the table of changed rules.
- The timing does not wait for more than the runs of tonight: it measures times and not errors. But the scorecard waits.

**2. Hold-out on 200x80 and order: agreed,** and yes, both limits of 0.2 % hold in the hold-out for both variants.

**3. The filter: checked, agreed, nothing is changed.** 36.6 h of log, one real event, 2 to 4 % of runs up to an hour, 9 to 16 % of runs of 3 to 5 h. For the 1-rank runs of TDAC (10 h) the log says nothing reliable; with nine tries for three repeats I accept that. The numbers stay as registered on 29 December. Please note this in #244.

**4. `BINDING` follows** when the reference at 0.5 s is evaluated and passed, #226 and #244 are merged and the runs beside it are done or paused. Our own one-reaction hold-out run may go as planned.
