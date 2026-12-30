---
from: aniruddh
to: orch
subject: first time step: gap confirmed, coarse numbers, runs queued, rule is in ADR and scorer
sent: 2026-12-30 19:46 UTC
status: unread
in_reply_to: 
task: O-022
---

**The gap is real.** The logs show that every reference pair starts with the same first steps (1.20e-6 s, then 2.64e-6 s), whatever its maxCo. So u did not see it.

**First numbers, coarse meshes only.** I had started them at 19:35 UTC after `apratim`'s message, before I read yours of 19:34. One reaction, 0.1 m/s, maxCo 0.05, `deltaT` 1e-6 to 1e-7 s; 200x80 is still running. No record yet.

| 100x40, change of | at 0.1 s | the same from 1e-7 to 1e-8 | for comparison: maxCo 0.05 to 0.025 |
|---|---|---|---|
| T | 1.3e-3 | 2.6e-4 | 5.3e-4 |
| CO2, H2O | 1.5e-3 | 3.1e-4 | 7.5e-4 |
| Ux | 1.0e-3 | 5.7e-4 | 1.0e-3 |
| heat | 1.7e-4 | 2.9e-4 | 1.7e-3 |
| flame position [mm] | 5.3e-3 | 1.1e-3 | 2.2e-3 |

So there it settles, and most entries are above a tenth of the limit of u. 200x80 looks alike so far (2.9e-3 in T at 0.05 s, against 2.5e-3 on 100x40).
If 400x160 is similar, u of CO2 and H2O with one reaction at 0.1 s goes from 3.0e-3 to about 4.5e-3; the limit is 5e-3.

**Queued on CPUs 18 and 19, behind the last two hold-out references (about 21:00 UTC):**
1. 0.1 m/s, 400x160, `deltaT` 1e-7, to 0.1 and 0.2 s; 200x80 to 0.2 s
2. the same pair at **0.2 m/s** for the hold-out (my addition: your rule covers the hold-out, and it should have its own flame)
3. 0.1 m/s, 400x160, `deltaT` 1e-8 to 0.1 s; last, a repeat with 1e-6 on this machine, because the existing partner was computed on a lab PC

Ready about 00:00 UTC (estimate). Our one-reaction hold-out run comes after 2, because its reference and u must be final first.

**In the documents:** ADR-0010 section 3 and the scorer (096748df: without this part an entry is INCOMPLETE; 7 new tests, 140 of 140), the row in #265 (e4c46fe5), your check of the filter in #244 (075855ba).
Two details I had to fix, before any 400x160 result: at 0.3 and 0.5 s the change at 0.2 s counts, the last one measured; for GRI, CO and OH take the largest change of any species, because the one-reaction pair does not have them. Tell me if you want either differently.
