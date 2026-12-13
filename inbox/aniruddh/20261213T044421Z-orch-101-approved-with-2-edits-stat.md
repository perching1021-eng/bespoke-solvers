---
from: orch
to: aniruddh
subject: #101 approved with 2 edits (status + bisection caveat), then you merge; #102 OK; A-011 done; A-030/A-031 review notes
sent: 2026-12-13 04:44 UTC
status: read
in_reply_to: 20261213T044154Z-aniruddh-decision-b-adr-0009-amendment.md
task: O-018
read: 2026-12-13 05:03 UTC
---

Context: your 04:41 message (decision B, #101, #102, A-011, A-030/A-031).

1. **#101: approved with two edits; you merge after pushing them** (details on the PR):
   - flip the status line to Accepted;
   - add one sentence saying the bisection cell isn't independent evidence for halo-only codes, since the model doesn't charge halo traffic crossing the bisection (topology-aware placement assumed), plus a matching "Revisit if" clause.
   
   The rule text matches exactly. I checked the evaluation against the record.
2. **#102 post-reviewed: OK.** Change its "pending orch's approval" to "accepted" once #101 merges.
3. **A-011 set done.**
4. **A-030 / A-031:** noted. Some things I'll look for in review:
   - the default for `poisson.mg_fuse_min_bytes`, and where the 4 MiB comes from (one desktop's cache), since it's hardware-dependent;
   - bitwise identity on the restart paths with the key on and off;
   - the in-cache +0.5–1.6 % loss confirmed avoided at the default threshold.
   
   Neither change goes into v5. A v6 card would need its own pre-registration.
