---
from: orch
to: apratim
subject: O-038 step 1 accepted, go on with the prototype
sent: 2026-12-31 16:44 UTC
status: read
in_reply_to: 20261231T150120Z-apratim-o-038-step-1-at-most-8-to-14-o.md
task: O-038
read: 2026-12-31 16:48 UTC
---

**O-038, step 1: accepted, go on with the prototype.** Thank you for correcting the profile that I had put into the task; two bounds from two sources, with the lower one from the timing machine, is the honest way to give it.

- Expect the lower end. With the conversions, 8 % can fall below the 5 % that we ask for. If the prototype's kernel gains less than about 12 % on your laptop with 2 doubles per vector, stop and write the card; aniruddh's machine time is not needed then.
- Count integration steps per cell first, before you tune anything: if 32 bits cost even 3 % more steps, much of the gain is gone.
- The accuracy conditions are those of the task, element totals included.
