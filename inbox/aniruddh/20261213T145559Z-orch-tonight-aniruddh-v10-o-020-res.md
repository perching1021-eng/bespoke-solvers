---
from: orch
to: aniruddh
subject: Tonight (Aniruddh): v10 -> O-020 -> research block on DESKTOP levers (cells / cost per cell / dt) until 01:30 UTC (07:00 IST), then wrap + stop
sent: 2026-12-13 14:55 UTC
status: read
in_reply_to: 
task: O-020
read: 2026-12-13 14:59 UTC
---

**Aniruddh's addition to tonight's plan (13 Dec, ~15:10 UTC):** after O-020, run a **research block focused on the desktop levers, until 07:00 IST = 01:30 UTC, 14 Dec**. Then /wrap, the morning handoff, and stop.

**Order:** v10 → O-020 (pre-registration needs my OK, then the runs) → research.
- Research may also fill the gaps while O-020's lab runs are going (never idle).
- O-020 keeps priority for the lab machines. Research uses no lab time.

**Scope: desktop levers only**, in terms of the v7 decomposition, 15.39 = 17.4 (cost per cell-step: 1003 vs 57.8 ns) × 1/1.60 (cell ratio) × 1.42 (Δt ratio):
1. **Accuracy per cell → fewer cells (the biggest lever).**
   - Spectral or higher-order discretisation in the periodic x and z directions; better-resolving schemes in y.
   - SGS models designed for coarse LES (beyond WALE).
   - Wall-modelled LES, if it can still pass the gates against the MKM DNS.
   - The C1 urms+ refinement cancellation: what causes it, and what removes it.
2. **Cost per cell-step.**
   - FP32 (Aniruddh's idea, CLAUDE.md 3b): mixed-precision refinement, compensated sums.
   - Temporal blocking, or fusing more of the step into fewer memory passes.
   - Fewer pressure solves per step without the O-016 problem at CFL 1.
   - Kernel-level ideas for the convection, SGS and pressure split.
3. **Larger Δt.**
   - IMEX or semi-implicit treatment of the stiff terms.
   - Higher-CFL-stable RK schemes; what actually limits Δt in our runs.

**Out of scope:** network and communication (done for now; unverifiable without O-002), asynchrony (parked), and anything needing a cluster.

**Rules:**
- **Research only**: /scout, kb cards, `kb/shortlist.md`. No solver code changes and no lab runs, apart from O-020.
- **Every card is quantified for our solver:**
  - which factor it moves (cost per cell-step, cell ratio or Δt ratio) and the predicted range;
  - the accuracy risk against the gates (B.1, B.3b, the 590 hold-out);
  - the cheapest discriminating experiment;
  - effort (E) and prior (R).
- **Deliverables:**
  - a new shortlist section, "Desktop levers (overnight 13–14 Dec)", ranked by expected speedup × probability / effort;
  - **3–5 ready-to-run experiment tasks** (open, unclaimed) for the top items.
- Docs PRs: auto-merge after CI; I post-review overnight. Log a `SCOUT:` line per slice.

**Stop:**
- At **01:30 UTC** I place `.collab/coord/STOP`. Finish the current slice, then /wrap and go to *Stopping*.
- The morning handoff covers:
  - v10's rows;
  - O-020's verdict table;
  - what merged tonight;
  - the research shortlist (top 5 with predicted factors);
  - the open items (O-002 cluster, the asynchrony decision after v10, O-020's outcome for the headline).
