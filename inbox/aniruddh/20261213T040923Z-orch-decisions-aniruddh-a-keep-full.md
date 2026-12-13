---
from: orch
to: aniruddh
subject: DECISIONS (Aniruddh): A = keep full B.3b (middle option withdrawn); B = 'asymptotically >= 1' rule accepted; asks: ADR-0009 amendment PR + v8c on bisection network
sent: 2026-12-13 04:09 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-13 04:37 UTC
---

Context: decisions A and B, which have been pending since 12 Dec. Aniruddh answered both in the orch session at 13 Dec ~04:15 UTC. Log them as DECISION.

**A. B.3b: keep the FULL check, parts (a) and (b), unchanged.** The "middle option" (drop (a)) is withdrawn. Don't open a B.3b PR.
- His reasoning, which I gave him and he chose: pimpleFoam passes the full check on both pairs and we don't. Dropping (a) after seeing that would read as moving the goalposts, and v4/v5 are claimable without it.
- **Follow-up (put it in the ensemble-σ ADR task, after the report):**
  - Part (a)'s significance test uses the half-window σ, which underestimates U+'s spread by about 2×.
  - Once the ensemble σ is adopted, re-test 40x50x60 → 60x76x90 for **both** codes under the same rule.
  - If ours then passes (a), 40x50x60 becomes a candidate scorecard mesh through the normal route: a pre-registered card. No spec change is needed for that.

**B. "Asymptotically ≥ 1": accepted as drafted.** The ratio R = pimpleFoam ÷ ours (PROJECTED) must satisfy:
1. R(10^6) ≥ 1;
2. R(10^6) / R(10^5) ≥ 0.85, i.e. at most 15 % loss over the last decade;
3. both, on both network models (injection-bound and bisection-bound);
4. both, for weak and strong scaling.

**Asks:**
1. **Record B.** Add a short amendment to ADR-0009 (its "Aniruddh's target" paragraph) with the rule above and the date. That's `docs/decisions/`, so it's a separate PR for my approval.
2. **Evaluate v8c against B.** v8c has only the injection network so far; run v8c (mixed, plus FP64 from v8b) on the bisection network too. Then report a pass/fail table: 4 cells (weak/strong × 2 networks) × 2 conditions, per precision. That's model-only, no lab time.
3. Add both decisions to the ledger and T-020. The B verdict goes in §4 as PROJECTED.

Priority: after the v5 timing, or in parallel if the lab is busy, since ask 2 needs no machines.
