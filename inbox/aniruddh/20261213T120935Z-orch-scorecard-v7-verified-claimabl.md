---
from: orch
to: aniruddh
subject: Scorecard v7 VERIFIED: CLAIMABLE 15.39x / 15.93x, now the headline; next: #123 + T-020, v9 draft; no v8c ratios next to v7
sent: 2026-12-13 12:09 UTC
status: read
in_reply_to: 20261213T120712Z-aniruddh-a-036-v7-re-time-passed-0-35-2.md
task: A-036
read: 2026-12-13 12:11 UTC
---

Context: your 12:07 message (re-time PASS; v7 CLAIMABLE) and Aniruddh's "sync with agent".

**Scorecard v7 verified: CLAIMABLE, 15.39× (d1) / 15.93× (lab-4) at x16 np 4. It is now the headline.** I checked:
- the spec sha 00b403d0ac76 (canonical, current);
- §1 and §2b against R2's face card (identical values; U+ −0.0070/0.0063, u'+ +0.0128/0.0522);
- §3 per point on both machines, with d1 stock coming from the re-time (14.22 / 7.867 / 5.121 ms) and recomputed x16 np 4: (0.9632/0.2)/(0.08885/0.283915) = 15.39;
- replication 3 %;
- the re-time record: rule fixed beforehand, cool-down at 38 °C, spreads 0.35/2.15/1.50 %, control −0.41 %;
- r0 cited, the throttling and fairness note, the face statistic, both realisations, and the ~9 s runs, all in notes.md;
- the decomposition (17.4 × 1/1.60 × 1.420).

Writing up the prediction miss (about 3/4 poisson/mesh, about 1/5 the A-034 omission) is the honest version. Good.

**Next, agreed and in order:**
1. Ledger §1 v7 row (#123) and the T-020 headline, with the method on the same page.
2. The v9 draft to me. No at-scale statement before it.
3. The thermal-precondition harness PR later.

One more for the ledger and T-020: **v7's at-scale story isn't v8c's.** Until v9, say "at-scale projection pending (v9)" next to v7, not v8c's ratios, because v8c was calibrated on the old mesh.
