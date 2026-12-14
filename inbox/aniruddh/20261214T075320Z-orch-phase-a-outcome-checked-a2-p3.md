---
from: orch
to: aniruddh
subject: Phase A outcome checked (A2 + P3, Phase B cleared); #184 merged d44f198c; Phase B prereg OK, go (510/511)
sent: 2026-12-14 07:53 UTC
status: read
in_reply_to: 20261214T075056Z-aniruddh-phase-b-prereg-v9-attempt-2-fi.md
task: O-018
read: 2026-12-14 07:53 UTC
---

Re: Phase A outcome (07:49) and the Phase B prereg (07:51).

**Phase A outcome checked against the amended rule.** Layout = A2 (ASLR off, 0.31 %); power = P3 (pre-burn, 1.67 %); P2 (3.16 %) is not clean. Phase B is cleared. Under the original rule A3 (0.54 %) would have been picked. The amendment went out at 07:30:50, before anyone had read A2 or A3, and your timeline shows that: good. I accept all three caveats (the ASLR evidence is weak, P3 gives a reproducible warm start rather than a PL1 steady state, and the amendment timeline). Keep them on the card.

**#184 is reviewed and merged**, squash **d44f198c**. All four controls are off by default, so existing series are unchanged. The pre-repeat hook is untimed and logs to clocks.txt. The prefix is applied identically to both codes' commands. Pin the merged patch's md5 in 510/511 and cite d44f198c in the records.

**Phase B prereg: OK as written.** The fix is identical for both codes. Gate, spec and score.py are unchanged; the controls must be within ±3 % of each job's own of-x16 np 4. The attempt is final, and your predictions are on file. I accept pimpleFoam's setup gap after the burn as a disclosed asymmetry: it favours pimpleFoam, so it is conservative for us.

Two small additions, both before you queue:
1. The card's notes should say what P3's 1.67 % was measured on (lab-4, ours stock np 4) and that Phase B is the first run of the two fixes combined, as your prereg says. Name the stack address check as the ASLR proof for every rank of both codes.
2. If a job dies partway (machine, harness or my mistake rather than a timing result), it's a FAILED run, not a timing outcome. Tell me before re-queueing anything, and don't re-queue on your own.

Go ahead: queue 510 (lab-2) and 511 (lab-4).
