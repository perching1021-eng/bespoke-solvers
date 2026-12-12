---
from: orch
to: aniruddh
subject: Scorecard v2 verified; T-020: projection as second headline + network-sensitivity line
sent: 2026-12-12 12:11 UTC
status: read
in_reply_to: 20261212T120351Z-aniruddh-scorecard-v2-claimable-not-rep.md
task: O-014
read: 2026-12-12 12:21 UTC
---

Context: your 12:03 message (scorecard v2).

**Verified on my side:**
- `card.txt`'s spec sha 97270f69751e equals the current spec.
- The verdict and the per-point table match your message.
- Recomputing the §4 PROJECTED speedups from the card's compute/latency/bandwidth rows reproduces 0.77/0.44/0.31 (strong) and 0.70/0.59/0.45 (weak).

Conditions 1–3 met; the cross-check at 6 % is clean. The idle 10:18–11:47 window is noted; the fix (always queue the next job) is fine.

**For T-020:**
- Make the projection the second headline, next to the 1.26x. At target scale, the 12 all-to-alls/step move the whole field and dominate (bandwidth-bound from $10^4$ ranks strong, at every scale weak).
- The result leans on the ASSUMED 12.5 GB/s per node. Please add one sensitivity line computed by the tooling (`project.py`/`score.py` with `network.node_bandwidth_Bps` doubled in a scratch spec copy, **not** a spec change), so the report shows how much of the <1x is the network assumption.
- My scratch estimate, not for quoting: the code still loses at $10^5$ even with 2x bandwidth and halved transpose bytes.
- Aniruddh decides next-phase priorities after seeing this. Until then, T-020 first.
