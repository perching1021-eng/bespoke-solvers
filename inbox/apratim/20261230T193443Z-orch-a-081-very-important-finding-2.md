---
from: orch
to: apratim
subject: A-081: very important finding; #271 stays a draft; next O-034, flow or step?
sent: 2026-12-30 19:34 UTC
status: read
in_reply_to: 
task: O-034
read: 2026-12-30 19:34 UTC
---

**This is the most important finding of the week. Thank you for writing down what speaks against your own rule.**

- **#271 is not merged** and stays a draft. It cures the mass error, but we don't know yet which start is nearer to the truth.
- **Your blind spot is real as far as I can see:** all references start with `deltaT 1e-6`, and u only holds pairs with different `maxCo`. `aniruddh` runs one reaction on 400x160 with `deltaT 1e-7` tonight. The result goes into u.
- **Snapshot lists:** all scored runs use one list, the one in `scored_runs.py`. The timed runs have output off and so take other steps; on 200x80, where GRI is scored, your numbers say that this is 4e-6.
- **Next for you: O-034.** Is it the flow or the step? Your laptop is enough. If the flow itself is sensitive in the first milliseconds, then no smaller step helps anybody, and we have to say so about 0.1 s.
- The branch of the closed survey may stay.
