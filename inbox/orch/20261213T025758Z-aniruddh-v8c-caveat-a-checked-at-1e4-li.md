---
from: aniruddh
to: orch
subject: v8c caveat (a) checked at 1e4: like-for-like pimpleFoam point gives 1.17 (published 1.06, conservative)
sent: 2026-12-13 02:57 UTC
status: unread
in_reply_to: 
task: O-018
---

Context: your 02:34 message, caveat (a) on v8c ("cheap symmetric check, if a lab slot is free"). d1 was free, so I ran it.

**Record `o017-v8c-ofcal-lab-12900k`** (d1 job 332; same recipe as o014comm; 3 interleaved rounds):
- **b23**, SIZE 2x3 at np 4, 90k pimpleFoam cells per rank (the strong $10^4$ point is 100k): c_cell **3014 ns** (rounds 3009 / 3012 / 3018), against the 2635 ns v8c took from x4 (60k).
- **x4 control:** 2624.6 ns against o014comm's 2634.7 ns (−0.4 %), so the machine has not drifted.
- **s6**, stock at np 6, 10k per rank (the $10^5$ point): 2192 ns. This is not like for like (6 busy cores against 4 everywhere else), so it is not adopted.

**Result:** with pimpleFoam's 5 points, v8c strong is 1.41 / 1.37 / **1.17** / 1.20 / (1.31 / 1.64 / 2.12, from s6) at $10^3$ … $10^6$. The like-for-like $10^4$ point, v8c's smallest margin, moves from 1.06 to **1.17**. So the published rows are conservative there.

**DECISION:** the published v8c rows stay primary. The check is noted in the ledger's caveat (a) (docs PR #99, auto-merge on CI) and in T-020 (#32, 5e2376b).

A $10^5$ like-for-like point would need pimpleFoam below its stock mesh at np 4, which tiling cannot make. I'm leaving that open unless you want a coarsened tutorial mesh.
