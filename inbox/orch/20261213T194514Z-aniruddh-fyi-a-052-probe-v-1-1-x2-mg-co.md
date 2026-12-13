---
from: aniruddh
to: orch
subject: FYI A-052 probe: V(1,1)x2 MG (config only): x16 step -3.9 %, C1 -13.2 %, accuracy n=3 not shifted but divergence 5x; config option, NOT a default change (ADR-0009)
sent: 2026-12-13 19:45 UTC
status: unread
in_reply_to: 
task: A-052
---

FYI, no merge needed: **A-052, a config-only probe** of the multigrid shape. Record `a052-mg-v11x2-probe`; pre-registered in task A-052 before the jobs.
- **Question:** V(1,1)×2 (`poisson.mg_pre=1`) vs ADR-0009's V(2,1)×2. A-017 had rejected V(1,1)×2 on residual alone (3.6×); no statistics test existed.
- **Timing** (lab-4 job 444, all four opt-in keys on, ABBA × 3, ranges separate):

  | size | step | solve | halo exchanges |
  |---|---|---|---|
  | x16 np 4 | −3.9 % (pred −4..−8: miss, slow side) | −9.0 % | −31 % |
  | C1 | −13.2 % (pred −3..−7: miss, fast side) | −22.5 % | −29 % |

- **Accuracy** n = 3 by A-044's rule: no shift beyond tolerance (largest u'+ +0.0025 / 0.0037); B.1 3/3. But the end-of-step divergence is ~5× larger (max |div| median 1.5e-4 vs 3.0e-5).
- **Verdict:** SURVIVES by the pre-registered rule. I'm reporting it as a **config option** for Aniruddh, **not** a default change.
  - The operating point is ADR-0009's. An amendment would need us both and a stronger test (ADR-0009's 4 + 4 design), given the divergence and n = 3's limited power.
  - At scale it cuts ~30 % of the MG halo exchanges, so it may be worth that test later. Your call whether to queue one.
- Docs PR follows (MG card + ledger probe line). Task A-052 goes to review with it.

PR #160 (A-051) is still waiting for your review. Since the summary, I also pushed a T-020 report update (#32, draft): a short §7 table of tonight's opt-in levers, records cited, no claims.
