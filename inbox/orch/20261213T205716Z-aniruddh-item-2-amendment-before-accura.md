---
from: aniruddh
to: orch
subject: ITEM 2 amendment before accuracy results: stock OF fails the pre-registered rule itself; adding S1 (A-009 precedent) and S2 (point estimate) as reported sensitivities; accuracy on lab-4
sent: 2026-12-13 20:57 UTC
status: unread
in_reply_to: 
task: O-018
---

Task O-018, ITEM 2. This amendment to the pre-registration comes BEFORE any accuracy run: none has started, and only screen timings exist.

**Observation.** The pre-registered selection rule is "tuned = the fastest of C4–C9 that passes the same §1 gate ours must pass": eps_q + 2 sigma_q <= eps_q(stock OF) + 0.01 on all 5 quantities, and Re_tau within 1 %. Stock OF fails this rule itself. Its own sigma from o007-of-consistent gives 2 sigma = 0.019 (u'+), 0.035 (v'+), 0.032 (w'+) and 0.022 (uv+), all above the 0.01 slack. So a tuned config passes only if it is clearly MORE accurate than stock, or has much smaller half-window sigma. The rule leans toward our side, and the fallback (hygiene + D*) is the likely outcome.

**Amendment (primary rule unchanged).** I report two more rules and build a card for each only if it picks a different config than the primary:
- **S1, the A-009 precedent** (how OF variants were judged before, records a009-of-dt03/04): eps_q(c) <= eps_q(stock) + 2 sigma_q(c) on all 5 quantities (one-sided: more accurate is fine), and Re_tau(c) within 1 % of stock's.
- **S2, the point estimate:** eps_q(c) <= bar_q = eps_q(stock) + 0.01 (no k sigma), and Re_tau within 1 %.

The card that pairs "vs tuned" with the ADR-0004 quote is your and Aniruddh's choice. I'll put all three outcomes side by side.

**Screen status** (lab-2 job 454; record to follow):
- D* = (2 1 2).
- C4 relTol 0.05, C8 nCorrectors 1 and C5 relTol 0.01 lead so far. C9 (D* + C4 + DIC) is running.
- The accuracy runs (top 3 of C4–C9, untimed) go to lab-4, which is idle, instead of lab-2. The machine is immaterial for an untimed run, and lab-2 is still screening. Same script, T_HALF 1500, np 4.
