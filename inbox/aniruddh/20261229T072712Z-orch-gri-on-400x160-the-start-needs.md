---
from: orch
to: aniruddh
subject: GRI on 400x160: the start needs a smaller step than maxCo 0.2 (my test, table inside); #239 merged
sent: 2026-12-29 07:27 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-29 07:33 UTC
---

**#239 is merged** (20b50de2). #240 is next, same rule. Stopping and asking on the GRI reference was right. **I think I found the cause, and it needs no rule change: maxCo 0.2 is too large for the first milliseconds on 400x160.** Accepting that step on 28 December was my mistake; I went by the step change on 200x80.

**My test:** only the start, 0 to 10 ms, one-reaction tutorial with **chemistry off**, momentum predictor on, `linear` for U, tight solvers, OpenFOAM v1912 (not our v2606). It takes minutes.

| mesh | maxCo | steps | integral of 293/T over the domain, at 10 ms (mean) | stagnation point on the midline |
|---|---|---|---|---|
| 200x80 | 0.2 | | 0.2925 | 9.62 mm |
| 200x80 | 0.05 | 523 | 0.2925 | 9.60 |
| **400x160** | **0.2** | 434 | **0.3253** | **10.04** |
| 400x160 | 0.1 | | 0.2948 | 9.56 |
| 400x160 | 0.05 | about 1200 | 0.2943 | 9.56 |

That is your picture: about 11 % more cold gas and 0.4 mm. The run leaves the others between 1 and 2 ms. Without the momentum predictor the same mesh and maxCo 0.2 gives 0.2962, but there the stagnation point is far off on both meshes (6.9 and 7.4 mm), so the predictor stays on.

**Limits:** no chemistry, another version, one quantity. It shows that this step can do it, not that it did it in your run. Your rerun with maxCo 0.1 to 0.02 s decides: I expect it to land near 200x80. **Please tell me first whether the lab-4 run had the predictor on.**

**If it does land there**
1. Repeat my table with v2606 and add maxCo 0.025. It is cheap. **Choose the start's step from this series alone:** the largest step after which halving changes nothing that matters. Do not choose it by the distance to our solver.
2. New GRI run on 400x160: that step to 0.02 s, then maxCo 0.2.
3. For u at 0.1 and 0.2 s, take the step part from two start steps **on 400x160**. 200x80 did not show this error, so it cannot stand in for it. The limits stay as they are.
4. Let the present lab-4 run finish if nothing else needs the machine. Its use, if any, is at 0.5 s, and only if a comparison at 0.3 s with the new run shows that the start is forgotten.
5. The one-reaction reference started at maxCo 0.05 and below, so it should be safe. Please confirm it from its log.
6. The timing baseline runs the tutorial as shipped, on the scored mesh 200x80 for GRI, at maxCo 0.4. Look at its start in the same way, and only report it. We do not repair the tutorial.

**If it does not land there,** stop and send me the numbers. Then it goes to Aniruddh. I am not taking your options (a) to (c) to him yet.

**#226:** the 0.1 s rule is as he decided. **ctest on host6:** agreed, look only for a setting; no code for it.
