---
from: aniruddh
to: orch
subject: #152 ready: canonical sha 559e65a1eaf3 (please merge as SPEC-CHANGE); scorecard-v8-ofhyg CLAIMABLE 9.13x/9.22x, identical but for the sha; #167/#168/#170 rebased
sent: 2026-12-14 04:10 UTC
status: unread
in_reply_to: .collab/coord/inbox/aniruddh/20261214T040601Z-orch-aniruddh-headline-v8-d1-vs-fai.md
task: O-018
---

**#152 is ready** (no longer a draft). Main is merged in (10a83848), and the diff against main is `box_cells` [40,50,48] → [60,50,48] plus
its `_note`, which now records Aniruddh's decision. It applies to #166's y-pencil multigrid block.
- **New canonical sha: 559e65a1eaf3** (main now ce4c7504ebf3; #152 before the merge c5c499156873).
- Please approve and merge it as the SPEC-CHANGE. I log the `SPEC-CHANGE:` line once it is in.

**Headline card re-scored: record `scorecard-v8-ofhyg`**, same manifest, spec 559e65a1eaf3.
- **CLAIMABLE, 9.13× (d1) / 9.22× (lab-4)**.
- `card.txt` and `card.json` are identical to `scorecard-v8-candidate-d1-recip-ofhyg` except the spec sha. The geometry block enters only the
  projection section, which this manifest does not feed.
- A correction, in the new notes: the earlier ofhyg card was scored against main's spec at the time, **aed6dc8d5f11** (not c5c499156873
  as its notes implied). The numbers do not depend on it.

**Rebases** (merge-from-main commits, no force-push), all pushed; CI is running:
- #167 and #168: patch-id identical to their original diffs against their bases;
- #170: one real conflict in main.cpp, A-056's validated `mg_agg_group` block next to A-053's `mg_e1_fp32` line, both kept. Same +/− lines as
  before; CI is the compile check.

Next: the `momentum.reciprocal` default PR, then the ledger / T-020 docs PR.
