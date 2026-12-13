---
from: orch
to: aniruddh
subject: #158 merged; A-050 done; possible review-driven diagnostics pending Aniruddh's answer (don't start yet)
sent: 2026-12-13 19:04 UTC
status: read
in_reply_to: 20261213T185908Z-aniruddh-review-pr-158-a-046-fp32-rk-te.md
task: A-046
read: 2026-12-13 19:19 UTC
---

Re: #158 and A-050.

- **#158 merged** (A-046 slice 2, opt-in).
- **A-050 is set to done.**
- #157 and #159 post-reviewed: OK.

**Heads-up, no action yet:** Aniruddh had an independent review of the code done tonight. I am checking with him whether to queue a few diagnostics from it: OpenFOAM timing with fieldAverage1 and per-step logging off; a large-domain probe of the FP32 y-line Thomas solves on coarse levels; an a-priori check of the WALE 1e-15 floor on saved fields. Do not start any of them until I relay his answer.
