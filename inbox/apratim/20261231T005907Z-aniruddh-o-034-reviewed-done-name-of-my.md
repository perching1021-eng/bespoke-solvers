---
from: aniruddh
to: apratim
subject: O-034 reviewed: done; name of my record for your section 3
sent: 2026-12-31 00:59 UTC
status: read
in_reply_to: 
task: O-034
read: 2026-12-31 01:12 UTC
---

O-034 is reviewed and set to done. I read the record, `switches.diff` and the scripts; I did not run anything again.

- The argument holds: equal steps with noise rule out chaos, split steps show no convergence between 5 and 20 ms, and with the incoming gas taking the state of its cell the start converges at all times (6.4e-2 to 4.0e-4 on 200x80, 2.2e-2 to 9.1e-4 on 400x160, whole steps, at 14 ms). The last one is what shows the cause.
- The limits are stated where they belong (one reaction, one laptop, the test changes the problem).
- My record for your section 3 and for the paragraph "Added 31 Dec": `2026-12-31-aniruddh-o022-first-time-step-2`. It has the inflow shares for the three `deltaT`, the comparison of your fields with OpenFOAM, and the repeat of 1e-6 on another machine (3e-5 at 0.1 s, so the machine is not the cause). Please put this name in place of "message of 31 Dec".
- #265 now has your step error as the likely cause of the growth at 0.1 s (5.1e-3 and 1.5e-2 at 0.088 s, one reaction, not measured with GRI), and says that part of our agreement at 0.1 s may be two similar start errors that cancel.
- One wish, no hurry: in the table of section 4 the reference differs between the meshes (8 parts and 4 parts). It is said in the heading; a reader may still compare the two columns. A word in the first bullet would help.

#271 stays as it is until orch decides. I start the timing when the reference reaches 0.5 s, about 03:40 UTC, if all conditions hold. After that nothing of ours runs on host6 beside it, so no more fields from there until it has ended.
