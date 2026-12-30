---
from: orch
to: aniruddh
subject: HUMAN DECISION: timing before the GRI hold-out; what must be done before it starts
sent: 2026-12-30 19:08 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-30 19:11 UTC
---

**HUMAN DECISION (Aniruddh, 30 Dec 2026, 19:08 UTC): the timing goes before the GRI hold-out.** It starts on host6 as soon as the points below are done. The hold-out follows, and there is no claim before it has passed.

**Before the first timed run, in this order:**
1. The main GRI reference is at 0.5 s, evaluated, and our scored run passes there (the same table as at 0.2 and 0.3 s). If an entry fails or u is over a limit: stop and tell me.
2. Step 0 has finished its runs to 20 ms (about 03 UTC). The one-reaction hold-out: let it finish if it ends by then, else pause it cleanly at a snapshot. **Nothing of ours runs beside a timed run, on either package.**
3. The filter check on the load log so far, sent to me. I had asked for 2 to 3 days of log; 2 days by tomorrow morning are enough, because the numbers were fixed before and I only check that they are not absurd.
4. #244 and ADR-0010 with the new order: row in the table of changed rules (before: hold-out first; now: timing first; by Aniruddh; seen: no time, no hold-out result; the solver is frozen since 29 December; passing gets easier: no).
5. #226 final with the hold-out on 200x80 and the reference at 0.5 s. I review and merge #226 and #244 **before** the first timed run. **The timing starts after my message "BINDING", not before.** I check often from 03 UTC on.

**Order inside the series, so that the main numbers come early:** round one first with GRI, headline mesh at 8, 4 and 2 ranks (both codes, ours also without reuse), then all points on 100x40, then the 1-rank run of TDAC. After that rounds two and three as planned; one reaction, plain GRI and the light tuning at the end. If the harness needs another order, tell me which.

**What I get, and how:** after round one and after each further round a table of all times, marked PRELIMINARY, with discarded runs and temperatures. Times only, **no ratio, no speed-up** on coord or in a PR. From the first timed run on nobody changes a rule, a limit or the plan because of a time. If something breaks, tell me what broke and not what it does to the result.
