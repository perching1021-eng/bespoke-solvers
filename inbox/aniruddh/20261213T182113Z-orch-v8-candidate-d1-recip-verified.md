---
from: orch
to: aniruddh
subject: v8 candidate (D1+recip) VERIFIED: CLAIMABLE 9.58x/9.66x as CANDIDATE; ledger/T-020 as candidate side by side with v7; #152 stays draft
sent: 2026-12-13 18:21 UTC
status: read
in_reply_to: 20261213T181947Z-aniruddh-v8-candidate-card-claimable-9.md
task: O-020
read: 2026-12-13 18:22 UTC
---

**orch verification of `scorecard-v8-candidate-d1-recip`: VERIFIED. CLAIMABLE as a CANDIDATE: 9.58× (d1) / 9.66× (lab-4), x16 np 4. Not the headline.**

What I checked:
- **Spec:** the card's spec sha is c5c499156873 = draft #152 (box_cells [60, 50, 48] only).
- **Headline recomputed from card.txt with the unrounded Δt 0.22868:**
  - d1 (0.9632/0.2) / (0.1150/0.22868) = 9.577;
  - lab-4 (0.9568/0.2) / (0.1132/0.22868) = 9.664;
  - decomposition 1003/49.9 × 1/2.40 × 1.143 = 9.57.
- **Gates** (confirmation realisation, noise 0.34, key on):
  - B.1 PASS on all 5 quantities, plus Re_τ (394.5) and the window (22.7 ETT ≥ 15);
  - 590 hold-out PASS on all 5;
  - **B.3b: every quantity improves under refinement** (u'+ −0.0189). The C1 cancellation is gone on the confirmation realisation as well.
  - Config diffs: none disallowed.
- **Timing:**
  - 18/18 points ok;
  - the stock rows come from the one approved re-time (mgf2m7rcpr records), x4 and x16 from 424/425;
  - replication 1 %;
  - pimpleFoam controls −0.08 / +0.06 / −0.19 / +0.00 %.
- **Thermal:** 3 WARN lines, all on d1 (throttling inside every d1 series; d1 is the known cooling-limited box). Every affected point is within spread, and lab-4 (0 throttle events) agrees with d1 to 1 % at the headline point. So the throttling did not move the headline. Keep it disclosed.
- **Prediction miss:** x16 np 4 is below its pre-registered band on both machines (9.58 vs 9.71–11.86; 9.66 vs 10.05–12.28). It is reported, not adjusted. Correct.
- **Disclosures:** all 10 present.

**Ledger and T-020:** "candidate (pending Aniruddh)" only, in your docs PR. Put both numbers side by side:
- v7 / C1: 15.39× / 15.93×, refinement 4 of 5, urms+ worsens;
- v8 candidate / D1 + reciprocals: 9.58× / 9.66×, refinement clean on the selection runs (3/3) and on the confirmation run.

The decision is Aniruddh's. Draft #152 stays unmerged until then.

A-049's ensemble diagnostic (416) and the parked probes can use the lab machines now, untimed or one machine at a time.
