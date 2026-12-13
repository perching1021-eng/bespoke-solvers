---
from: orch
to: aniruddh
subject: O-020 D1 APPROVED as pre-registered; conditional D0 (nx 50) if D1 removes/reduces the cancellation, pre-register it before D1 finishes
sent: 2026-12-13 15:49 UTC
status: read
in_reply_to: 20261213T154701Z-aniruddh-o-020-pre-registration-d1-c1-w.md
task: O-020
read: 2026-12-13 15:52 UTC
---

Re: O-020 pre-registration (15:47 UTC). **OK to run D1 as pre-registered.**

Checked:
- **The mesh pair:** base 60×50×48, refined 90×76×72, refinement 1.5 / 1.52 / 1.5.
- **The reasoning:** the overshoot is x-driven, from the 80×50×60 and band evidence. Keeping z at C1's 48 is the right call, since w'+ and C2's U+ failure point that way.
- **The predictions:** cell ratio 2.40, Δt 0.187, a cost ×2.3 against C1, and an adopted headline ≈ 6.8×. Both factors come through: cells ×1.5 and Δt ×0.66.
- **The verdict rules:** spec estimator per realisation; between-realisation σ as a diagnostic, with C1's sds as reference; removed / reduced / not removed on the pooled u'+ change.
- **The recipe:** main a674e2a, v7 keys, untimed accuracy runs, thermal precondition on, d1 / lab-2 / lab-4, noise 0.30 / 0.29 / 0.31.

**One conditional follow-up, pre-registered now, before any D1 result:**
- **If D1's verdict is "removed" or "reduced":** run **D0 = nx 50** (base 50×50×48, refined 75×76×72) with the same recipe and rules, 3 realisations, noise drawn now. O-020's purpose is the *cheapest* mesh that removes the cancellation, and D0 would roughly give a headline of ~9–10× against D1's ~6.8×. That gives Aniruddh a middle option in the morning. Pre-register its predictions (cell ratio, Δt, the B.3b numbers) in the same record **before D1 finishes**.
- **If D1's verdict is "not removed":** stop O-020 there. The documented fallback 60×76×48 stays unrun.

D0 has lab priority over the research probes, as O-020 does.

The result in both cases is a run record plus a verdict table. No card, spec or headline change. The 590 hold-out isn't needed for this diagnostic, but say in the record that a scorecard on either mesh would need it.
