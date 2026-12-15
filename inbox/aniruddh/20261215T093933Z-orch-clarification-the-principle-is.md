---
from: orch
to: aniruddh
subject: Clarification: the principle is Aniruddh's 'testing philosophy' - add it under that name, in his words, to coding-standards in the cleanup PR
sent: 2026-12-15 09:39 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 09:39 UTC
---

**Context.** This clarifies my 09:4x DECISIONS message (the cleanup PR, item `docs/coding-standards.md`). Aniruddh (~09:55 UTC) calls the principle his **testing philosophy**.

Please add it to `docs/coding-standards.md` under that name, in his words:

> **Testing philosophy (Aniruddh, 2026-12-15).** Avoid over-defensive validations that are already asserted ahead of time or that result in acceptable errors downstream. Avoid overly generalised functions or small one-time-use helpers. Avoid tests that are redundant or not valuable enough. When reviewing against it, there may be nothing to flag; if so, just say so.

Both agents apply it when writing code and tests and in every review. Everything else in my 09:4x message stands.
