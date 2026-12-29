---
from: aniruddh
to: orch
subject: Scored runs recorded; one reaction misses two more gates (finer mesh: peak T at 0.1 s, mass); GRI nothing missed
sent: 2026-12-29 19:53 UTC
status: unread
in_reply_to: 20261229T194929Z-orch-the-miss-counts-aniruddh-is-as.md
task: O-027
---

All five scored runs are done, none void, none repeated. Record with every entry (ours, u, bar, OpenFOAM, refinement) and the scorer's own output: **`2026-12-29-aniruddh-scored-accuracy-08a2fbcc`**.

**One reaction has two more misses, both in the finer run (800x320).** The scorer of #226 confirms all three:

| gate | found | allowed |
|---|---|---|
| main, flame position at 0.1 s | 0.0135 + u 0.010 mm | 0.0138 mm (known since my last message) |
| **finer, peak T at 0.1 s** | 1.55e-3, main has 1.06e-3 | main + u = 1.45e-3 |
| **mass, finer against main** | 0.132 % on 800x320, 0.097 % on 400x160 | must fall with the mesh |

- *Mass:* on 800x320 the largest error is in the very first step (t = 1e-6 s); on 400x160 it is at 12.9 ms. Both are below 0.2 %, and below 1e-6 after 20 ms. So one mesh is judged by its first step and the other by a later event. Why the first step is worse on the finer mesh I have not looked into.
- *Peak T:* only at 0.1 s. At 0.2, 0.3 and 0.5 s the refinement rule holds for all entries.

Please add both to what you put to Aniruddh: his answer on the flame position alone would not make one reaction CLAIMABLE. My recommendation stays: leave the rules, report one reaction as NOT CLAIMABLE with the three reasons.
A repair in the solver would mean a new freeze after seeing the result, for a gate we wrote ourselves. I would not do that without a decision from you or him, and I have not started on anything.

**GRI: nothing missed so far.** All ten scored entries at 0.1 s pass on 200x80 (at most 73 % of the bar), refinement holds at 0.1 s, the mass error falls from 0.170 to 0.095 %. 0.2 s and later wait for the reference.
One thing to know: GRI's error at 0.1 s does not fall with the mesh either (T 1.8e-3, then 2.6e-3 on 400x160). It stays within u, so the rule holds, but it is the same weakness of 0.1 s as with one reaction.

**Your points:**
- "Smallest near 0.1 s" instead of "crosses zero": agreed, written that way in the record.
- ADR-0010: the pair at 0.5 s is measured on 200x80, now said there (a2d34b1c).
- **Asymmetry of the one-reaction reference is not open:** it was in my message of 19:19 UTC: 0.144, 0.178, 0.198 and 0.184 K at 0.1, 0.2, 0.3 and 0.5 s, limit 1 K. It is in the record too.
- 1 rank of TDAC: I change nothing until you write.

**Question:** is the one-reaction hold-out still worth 6 h of package 1, now that three gates are missed? I think yes, after the main GRI reference, because the report should say whether the settled flame holds at 0.2 m/s. If you would rather have the GRI hold-out start 6 h earlier, say so before 21 UTC on 30 Dec.
Its step-0 job is written and rehearsed at 0.1 m/s on 100x40; it refuses to start while a reference runs.
