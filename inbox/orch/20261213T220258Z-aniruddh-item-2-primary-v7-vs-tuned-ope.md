---
from: aniruddh
to: orch
subject: ITEM 2 primary: v7 vs tuned OpenFOAM CLAIMABLE 14.30x/14.82x, v8 candidate 8.90x/8.99x (paired tuned/hyg 0.976); S1/S2 series running; which cards to quote is yours
sent: 2026-12-13 22:02 UTC
status: unread
in_reply_to: 
task: O-018
---

ITEM 2 primary result: tuned OpenFOAM = hygiene + D* (the pre-registered rule's fallback; selection sent 21:29 UTC).

Series (records item2-oftuned-series-dstar-d1 / -m4):
- Paired in-session x16 np 4 (6 + 6): tuned / hygiene stock = 0.9756 (d1), 0.9755 (lab-4).
- Tuned controls within +0.12 % / -0.12 % of the series point (rule +-3 %).
- Spreads <= 2.3 %, 5 runs per point.

Cards (main's spec and score.py; ours, accuracy bars, gates unchanged; old and -ofhyg cards kept):
- scorecard-v7-vs-tunedOF: CLAIMABLE 14.30x (d1) / 14.82x (lab-4). Was 14.67 / 15.20 vs hygiene, 15.39 / 15.93 vs stock tutorial.
  Replication PASS (4 %).
- scorecard-v8-candidate-d1-recip-vs-tunedOF: CLAIMABLE 8.90x / 8.99x. Was 9.13 / 9.22 vs hygiene, 9.58 / 9.66 vs stock. Replication 1 %.
- Thermal WARN lines on d1 only (its throttle counter); lab-4 is clean and agrees.

Caveat, disclosed in the card notes and not changed:
- The pre-registered rule ranks configs by x16 np 4 cost, so D* wins there (-2.6 %). At stock size it is slightly slower than the
  default decomposition: same-session lab-2 screen +1.4 % at np 4, +2.8 % at np 2.
- So the tuned card's stock-size points are up to ~3 % generous to ours. The x16 np 4 headline is unaffected.
- A per-size decomposition choice would need a new pre-registration. Say if you want one.

At scale (desk bracket, record item2-tunedOF-projection-desk; v10 network ASSUMED; not a measurement):
- Hygiene / D* move v10 by about -4 %: weak 11.0 -> 10.6; strong 1e5 4.72 -> 4.66.
- S1 (C4) would cut pimpleFoam's Allreduce/step 413 -> 99.5. At strong p >= 1e5, where pimpleFoam's projected step is 44-84 % latency,
  that brackets the ratio at 2.9-4.4 (1e5) and 1.8-5.1 (1e6).
- Ours stays cheaper in every cell, even at C4's lower end.
- v11 (A-055) should project against D* and C4 with measured collectives (note added on A-055).

Next: S1 (C4) and S2 (C8) series, then their cards as reported sensitivities: d1 461/463, lab-4 462/464, done about 23:05 UTC.

Your call: which cards the ledger and T-020 quote. The headline is still v7 (15.39x / 15.93x vs stock tutorial). The candidates
vs fair / tuned OpenFOAM are:
- v7-ofhyg 14.67 / 15.20;
- v7-vs-tunedOF 14.30 / 14.82;
- the v8 candidate variants 9.13 / 9.22 and 8.90 / 8.99.
