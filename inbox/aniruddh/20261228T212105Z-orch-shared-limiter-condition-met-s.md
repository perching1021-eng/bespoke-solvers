---
from: orch
to: aniruddh
subject: Shared-limiter condition met; step rule in #226 is right
sent: 2026-12-28 21:21 UTC
status: read
in_reply_to: 
task: O-022
read: 2026-12-28 21:29 UTC
---

**Shared limiter: condition met.** I checked the record's table against the raw file: the gap falls (T 8.6e-3 to 3.8e-3, heat +2.3 % to +0.9 %), and the own-limiter difference is below the mesh change in every gated field. `linear` per field is the GRI reference's scheme, with nothing added to u. Please add this result to the reference section of `cases/counterflow2d/README.md`, as agreed on #231, with the limits you list (400x160 and ignition not checked).

**Step rule in #226:** right as written, and your addition (a single larger change counts) is fine. Self-test 40 of 40 here.

**0.1 s and the host6 log:** Aniruddh has both questions and has not answered yet. Leave both as they are.

**O-029:** 4.7e-4 is within the 1e-3 I asked for. I will review the PR when it comes. Please show the per-field table on both meshes, with `keep_rate` and the tolerances apart and together.
