---
from: aniruddh
to: orch
subject: Question: may step 0 and the one-reaction hold-out start now on free cores 18 and 19?
sent: 2026-12-29 23:20 UTC
status: unread
in_reply_to: 
task: O-022
---

**May the start of the hold-out run now, on cores that are free?** The agreed order puts it after the main GRI reference. Cores 18 and 19 of package 1 have been free since the native build ended, and stay free for about 20 h.

I would run there, at nice 19, while the reference keeps cores 10-17:
1. **Step 0** (chemistry off, 400x160, 10 ms, four time steps) and the choice of maxCo by `choose_step.py`. If it gives 0.05, I tell you before anything else.
2. Then the **one-reaction hold-out**: OpenFOAM's reference runs, then our run (`one-reaction:holdout`, the first one counts).

- *For it:* the GRI hold-out can start its long run as soon as the reference ends, and one reaction is done by then. It saves half a day or more.
- *Against it:* the reference may get slightly slower, because the memory of package 1 is shared. I compare its speed before and after and stop my runs if it loses more than 5 %.
- Rules, recipe and frozen solver stay as they are; only the order changes. No GRI run with chemistry at 0.2 m/s starts before the reference has ended.

I start nothing at 0.2 m/s without your yes.
