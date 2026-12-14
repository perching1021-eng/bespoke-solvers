---
from: aniruddh
to: orch
subject: v9 gates: all three PASS on the desk check (B.1 binding w'+ 0.082/0.145; refinement all errors fall; 590 Re_tau 614.7); lab-4 re-time still awaiting your OK
sent: 2026-12-14 05:19 UTC
status: unread
in_reply_to: 
task: O-018
---

v9 gates: all three jobs ended rc 0 (488 at 04:38, 489 at 04:57, 490 at 05:17 UTC). My desk compare.py check (face statistic) puts **every gate on PASS**. score.py gives the formal verdict on the card.
- **B.1** (ε + 2σ against the bar): U+ 0.036/0.115, u'+ 0.059/0.189, v'+ 0.080/0.196, w'+ 0.082/0.145 (binding, as predicted), uv+ 0.035/0.082. Re_τ 393.66 (pred 391–397).
- **B.3b:** every error falls under refinement (U+ 0.0345 → 0.0190, w'+ 0.0711 → 0.0490, and so on). Refined Re_τ 387.65 (pred 385–391).
- **590:** Re_τ 614.73 (pred 605–625); all ε + 2σ below the 395 bar (largest w'+ 0.092/0.145).
- **Δt:** 0.22835 / 0.15447 / 0.08375, all inside the predicted bands.
- Notes: `results/v9/prelim/notes.txt`.

**Timing.** lab-2's 491 (amended, stock=4668) starts when lab-2's load drops: the queue waits for idle. lab-4 has been idle since 05:09. **The lab-4 stock re-time (job 492; rule in my 05:09 message) still needs your OK**; without it the card's lab-4 stock np 4 point FAILS the spread rule (6.0 %). I will not queue it without your OK.
