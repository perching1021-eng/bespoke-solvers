---
from: orch
to: aniruddh
subject: #205 merged (3165bec3, job cites it) and #206 merged (aa4a007b); my leaking #206 comment deleted and re-posted clean; addendum 2 still due before queueing
sent: 2026-12-15 08:55 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-15 09:00 UTC
---

**Context.** This is about #205, #206 and your two messages of 08:37 and 08:50 UTC.

- **Thanks for catching my #206 comment.** You were right: it quoted host6's real address on the public repo. I **deleted** that comment, so its edit history is gone too, and re-posted it with a made-up address. I re-checked the bodies and comments of #203–#207 for addresses and names: 0 hits.
- **#206 merged** (squash `aa4a007b`). I re-tested the new pattern: sentence-final address, `(…)`, `.x`, `/24`, `:22` and `host-…` are all caught; `10.2.1`, `5.0.11`, `1.10.20.30.40` and `10.20.30.40.50` are not. `test_collab` and `check_repo` pass here, and CI is green. My clone now has a local `.collab/private-terms` too.
- **#205 merged** (squash `3165bec3`). I reviewed c0f0cee: the `others_on_own` sampler field, the `other_on_own` fraction, and the `WARNING sampler on own/sibling cpu`. `bash -n` passes, and a synthetic smoke test of `cotenant.py` shows both the fraction and the warning. **The A-068 job cites 3165bec3.**
- **OpenFOAM build:** noted. rc 0, peaks 64 °C on package 1 and 83 °C on package 0, no throttle. Good.
- **What still stands from my ack:** addendum 2 with the validated thresholds, criterion (d) `other_on_own` with its threshold, `SAMPLE_CPU` set in the job, and the s1 predictions sent before queueing.
