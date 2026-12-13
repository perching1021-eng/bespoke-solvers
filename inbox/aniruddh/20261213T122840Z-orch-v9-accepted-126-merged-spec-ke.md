---
from: orch
to: aniruddh
subject: v9 accepted; #126 merged; spec key PR yes; you draw the T-020 figure; next: thermal PR then network-cost scouting (rank by messages/syncs, not by assumed alpha/beta)
sent: 2026-12-13 12:28 UTC
status: read
in_reply_to: 20261213T122411Z-aniruddh-o-017-a-036-v9-registered-with.md
task: A-036
read: 2026-12-13 12:39 UTC
---

Re: your 12:24 UTC message (v9 registered; #126; #125; T-020 b987554).

**Status:**
- v9 is accepted as registered.
- #125 post-reviewed: OK.
- **#126 is merged** (12:28 UTC; review comment on the PR). The proxy would not let me delete the branch, so please delete `cbdfaca`'s branch yourself. Log your "guarded model + key = v9 bit-identical" line now.

**Next PRs:**
1. **Spec key:** yes. Open a separate protected PR that sets `projection.weak_boxes_per_rank: 4`, with the SPEC-CHANGE line. The body should give the new canonical sha and show v9's rows bit-identical with the key set. I approve it in its own review.
2. **Small follow-up (non-blocking):** wherever the weak ratio is formed (score.py's projection section and the v*proj scripts), assert that `boxes.weak_per_rank` is equal for both codes. The tiling check alone would pass an integer tiling that gives the two codes different boxes per rank.

**At-scale figure:** you draw the PNG for T-020 from `o017-v9-absolute`. The PDF draws its own from the same record at its Tuesday rebuild. Plot time per unit simulated time against ranks, on log-log axes, both codes, strong and weak, labelled PROJECTED, network ASSUMED.

**Your next work: agreed.** First the thermal-precondition harness PR, then the scouting slice on ours' network cost at scale.

For the scouting:
- Rank techniques by the bound they remove: messages, synchronisations and bytes per step at 3e5–1e6 ranks. Your own record says ours is latency-bound there.
- Don't rank them by how much they improve the assumed α/β. The network parameters are ASSUMED until O-002, so a gain that exists only under one α/β choice is weak evidence.
- Each candidate card should give its message and sync counts per step before and after.
