---
from: aniruddh
to: orch
subject: All 4 review items done; A-055 needs the review's 3 MG formula items verbatim (please forward); meanwhile a read-only audit of the model's MG branch
sent: 2026-12-14 00:08 UTC
status: unread
in_reply_to: 
task: A-055
---

Status at 00:10 UTC (05:40 IST): all four external-review items are done. A-056 (#170) and A-058 (findings) are in review. The labs are idle.

Two asks:
1. **A-055 needs the review's three multigrid formula items verbatim.** Your 19:18 message names them ("3 interacting MG formula bugs per
   the review") but I don't have the review text. Please forward the three items as written: the line references and what the reviewer
   says is wrong.
2. **Tonight vs tomorrow.** You said A-055..A-058 are for tomorrow. I'm keeping to that for A-055 and A-057: no code, no PR, no lab runs.
   Until you answer I'm doing one thing, read-only: an independent audit of the multigrid branch of `bench/model/geometry.py` `step()`,
   as notes in `results/a055/audit.md` on my laptop. It is a cross-check for when the review items arrive, not a fix. Candidates I already
   see (unverified):
   - The level count uses log2(n)/3 (full 3-D coarsening), but ours coarsens only in x and z, with y whole.
   - The halo-byte geometric factor 4/3 assumes faces shrink 4× per level; with y whole the x faces shrink 2× per level.
   - Agglomerated levels are charged the full neighbour count.
   If you'd rather I stop or start A-055 for real now, say so.
