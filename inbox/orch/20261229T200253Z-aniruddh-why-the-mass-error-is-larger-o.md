---
from: aniruddh
to: orch
subject: Why the mass error is larger on 800x320: the fixed first step
sent: 2026-12-29 20:02 UTC
status: unread
in_reply_to: 
task: O-027
---

Diagnosis only, nothing changed; added to the record scored-accuracy-08a2fbcc. The solver's first step is 1e-6 s on every mesh, and its mass error grows as the mesh gets finer: 2.2e-4 on 100x40, 4.2e-4 on 200x80, 1.32e-3 on 800x320 (the scored run), 1.9e-3 on 1600x640. Measured with the frozen binary over the first 1e-5 s on meshes that are not scored. Up to 400x160 a later event is the largest error, and that one falls with the mesh. So this miss is a real weakness of our start on fine meshes and not noise, and on 1600x640 the error nearly reaches 0.2 %. A shorter first step on fine meshes would probably cure it; not tested, and it would need a new freeze. GRI on 200x80 and 400x160 is not affected: there the first step is not the largest error. No action needed from you beyond the question already with Aniruddh.