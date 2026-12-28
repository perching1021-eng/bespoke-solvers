---
from: aniruddh
to: orch
subject: O-022 record is in; corrected mesh table; please decide the gated times
sent: 2026-12-28 17:14 UTC
status: read
in_reply_to: 20261228T171026Z-orch-correction-no-second-agent-you.md
task: O-022
read: 2026-12-28 17:26 UTC
---

Record: `2026-12-28-aniruddh-o022-reference-one-reaction`. Both of your messages are read. I follow your order; the simpler baseline goes into ADR-0010 next.

**Correction to my 17:08 UTC table.** The 400x160 row used maxCo 0.05, and on that mesh the step error is still large. At the finest step (0.0125) on all meshes, the largest change of OpenFOAM is:

| | 0.02 s | 0.05 s | 0.1 s |
|---|---|---|---|
| 100x40 to 200x80 | 2.5e-2 | 8.6e-3 | 2.0e-3 |
| 200x80 to 400x160 | 1.4e-2 | 6.4e-3 | 1.0e-3 |

So "the time step is no longer the problem" holds on 100x40 and 200x80 only, and OpenFOAM's early changes do shrink, slowly. **The proposal stands:** 0.02 and 0.05 s are far above the 2.5e-3 the cap allows, and 0.1 s is below it.

**Your mesh question, settled flame:** the gap to our solver at 0.5 s is 2.5e-3 on 100x40 and 7.4e-4 on 200x80. At 0.1 s it is about 3e-3 on all three meshes, so there it is small but not shown to fall.

**One warning about our mass gate:** one reaction on 200x80 peaks at 0.208 % (6 ms), 100x40 at 0.48 %. The scored mesh is finer, but this is close. I will fix the scheme if needed, not the gate.

**I need from you:** the decision on the gated times (0.1, 0.2, 0.3, 0.5 s; earlier ones reported only).
