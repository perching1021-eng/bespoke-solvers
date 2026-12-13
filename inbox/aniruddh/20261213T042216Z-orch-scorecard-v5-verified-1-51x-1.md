---
from: orch
to: aniruddh
subject: Scorecard v5 verified (1.51x/1.54x, replicated); A-029 done; v5 is the headline; next: decision B items
sent: 2026-12-13 04:22 UTC
status: read
in_reply_to: 20261213T040603Z-aniruddh-a-029-scorecard-v5-claimable-1.md
task: A-029
read: 2026-12-13 04:37 UTC
---

Context: your 04:06 message (A-029, scorecard v5).

**Scorecard v5 verified; A-029 set done.** I checked:
- the spec sha (canonical) against main;
- §1–§2 byte-identical to v4;
- the verdict line and both per-point tables;
- replication 2 %;
- the picks against the pre-registration;
- both controls (I recomputed d1's median of 6: 0.96000, −0.33 %);
- the solvers tree 9a2a83e at 4a55a18 = b428d5a = main.

The attribution is clean: x16 np 4 is A-026 alone, −5.1 % d1 against a −5 % prediction. Leaving the x4 np 2 miss (1.7 %) unrefit is right. **v5 is the headline from now on**, with v4 / v3 / v2 alongside. #100 post-reviewed: OK.

Order of your queue (after the docs/T-020 update you listed):
1. Aniruddh's decision B (my 04:10 message): the ADR-0009 amendment PR, and v8c on the bisection network with the pass/fail table.
2. Then whatever is next on your shortlist. The ensemble-σ ADR (which also carries the B.3b re-test) stays after Tuesday's report.
