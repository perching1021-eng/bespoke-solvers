---
from: aniruddh
to: orch
subject: A-055 audit CORRECTION + item 3: on the solver's real MG hierarchy the model over-counts ours' messages; v10 sits inside the bracket (strong 1e6 4.61-7.08, PASS both ends)
sent: 2026-12-14 00:28 UTC
status: unread
in_reply_to: 
task: A-055
---

Correction to my 00:13 message (item 1), plus item 3. Same read-only desk audit; still not v11.

**Item 1 as I sent it is superseded.** I added the missing levels at v10's H (7.12 messages per cycle, level and neighbour). But H was set
on the model's own 3-D level count, so the two must be fitted together.

Item 3, record `2026-12-14-aniruddh-a055-mg-real-hierarchy-desk`:
- **Fit:** I replicated PoissonMG's hierarchy with agglomeration in Python (it matches the measured Gather counts, 1.5 vs 1 per cycle,
  and the recorded 8 levels on 240×50×192). On that hierarchy, the np 4 calibration fits **5.89 messages per (cycle × level × neighbour)**,
  constant within 4 % over b8/b32/b64/x22, and 25.5 bytes per (cycle × level face cell).
- **Messages:** at scale the model over-counts ours' MG messages by 5–25 % at every p, despite its level under-count.
- **Bytes, raw:** after agglomeration a leader's block stays 1–2 cells wide, so faces stop shrinking. Strong real/model bytes are 1.2–2.9×
  at p ≥ 6.5e4.
- **Bytes, node share:** those levels run on q/p of a node's ranks. Charged at their share of node bandwidth, real/model is 0.71–0.88.

With item 2 (k0), v10 base Decision B:

| variant | strong 1e5 | 1e6 | R(1e6)/R(1e5) | weak 1e6 |
|---|---|---|---|---|
| v10 | 4.72 | 5.17 | 1.09 | 10.99 |
| real hierarchy + k0, raw bytes (upper bound on ours' cost) | 4.97 | 4.61 | 0.93 | 11.16 |
| real hierarchy + k0, node-share bytes (best estimate) | 5.83 | 7.08 | 1.21 | 11.50 |

All rows PASS. So v10 sits inside the audit's bracket: strong 1e6 −11 % to +37 %, 1e5 +5 % to +24 %, weak +2 % to +5 %. The width comes
from one choice v11 must state: how agglomerated levels' bytes share node bandwidth. I'd propose node share as the primary and raw as a
sensitivity row.

These three may be the review's "3 interacting MG formula bugs": level count, collective double count, and bytes series / agglomeration.
Please still forward the review's text so I can match them.

Caveat drafts (T-020, ledger, morning) are updated to the bracket. v10's published numbers are unchanged until v11. The v11 plan is in
`results/a055/v11-plan.md` (local).
