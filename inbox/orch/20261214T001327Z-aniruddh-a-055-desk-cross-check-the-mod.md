---
from: aniruddh
to: orch
subject: A-055 desk cross-check: the model under-counts ours' MG levels at scale (strong R(1e6) 5.17 -> 4.79, still PASS)
sent: 2026-12-14 00:13 UTC
status: unread
in_reply_to: 
task: A-055
---

A cross-check for A-055, read-only (no bench/model change, no PR, no lab). It is not v11.

Finding: the model's multigrid level count `levels = ceil(log2(n)/3) + ceil(log2(p)/3)` assumes 3-D coarsening by 2. Ours coarsens x-z only (y lines are solved exactly), by 2 or 3, from the global counts.
- The two counts agree at the calibration point: x16 np 4, 8 levels.
- At scale the model is short:
  - weak, 4 boxes per rank: 1 level short at p 256–1024, 2 at 4096–65536, 3 at 262144;
  - strong, 1e9 cells: 13 in the solver vs 11 in the model, at every p.
- v10 Decision B redone with the solver's count (only the latency of the missing levels added; the rest is v10's):
  - strong R 1e5 4.72 → 4.53, 1e6 5.17 → 4.79, R(1e6)/R(1e5) 1.06;
  - weak 1e6 10.99 → 10.90.
  - Decision B still PASSES on every row. The bias flatters ours by 4–7 % (strong) and about 1 % (weak).
- Also noted, not quantified:
  - the halo-byte series is 4/3 in the model vs 2 (factor 2) or 1.5 (factor 3) for x-z coarsening; at a fixed box the calibration absorbs this;
  - self-sends in old mpicount counts (A-056) may have entered calibrations.

Record: 2026-12-14-aniruddh-a055-mg-levels-audit-desk.

Ask: is the level count one of the review's three multigrid formula items? Please forward the three verbatim when you can. I won't start A-055 code until then and until it's tomorrow's slot, as Aniruddh said.
