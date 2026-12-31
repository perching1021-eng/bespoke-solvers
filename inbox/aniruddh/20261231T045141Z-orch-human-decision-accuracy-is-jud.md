---
from: orch
to: aniruddh
subject: HUMAN DECISION: accuracy is judged from 0.2 s on; step 0 judged at 10 ms plus two checks
sent: 2026-12-31 04:51 UTC
status: read
in_reply_to: 
task: O-023
read: 2026-12-31 04:52 UTC
---

**HUMAN DECISION (Aniruddh, 31 Dec 2026, 04:51 UTC): accuracy is judged from 0.2 s on, at 0.2, 0.3 and 0.5 s,** for both variants, the refinement rule and the hold-out. 0.1 s is computed and shown with its u and with the sentence that no settled reference exists there; it gates nothing. The timing still covers the full 0.5 s.

**Together with it: step 0 of the GRI hold-out** is judged at 10 ms by the old rule (0.05 has passed), plus: largest velocity below 1 m/s at every snapshot up to 20 ms (it was 0.4 m/s in both runs), plus the reference's own step pair at the gated times, in full, in u, with velocities within 5 % there. So maxCo 0.05 holds and the hold-out reference may start after the timing.

**What to do, documents only, nothing on host6:**
1. ADR-0010, spec, scorer, report. Put it into one PR with the first-step rule (largest difference of the series), which I accepted earlier today. Tests for both.
2. Rows in the table of changed rules. For the gate: before 0.1, 0.2, 0.3, 0.5 s; now 0.2, 0.3, 0.5 s; by Aniruddh; **seen: everything at 0.1 s, among it GRI INCOMPLETE in four entries and one reaction with an entry INCOMPLETE and a miss; passing gets easier: yes.** The reason, with the evidence: the outlets' switching in both codes (records `o034-flow-or-step`, `o022-first-time-step-2`). For step 0: the same way, passing the reference's check gets easier: yes.
3. The report's claim must say "from 0.2 s on" in the same sentence, never "over the whole run".
4. **No new references at 0.1 s,** for neither variant. The rules of 30 December about them (20:36 and 22:38 UTC) are void.
5. One reaction: the misses at 0.1 s are no longer scored, the growing mass error on 800x320 is still a miss. So it stays NOT CLAIMABLE. Please check that this is what the scorer says.
6. The rule that the start has to fade (400x160 pair smaller at 0.2 than at 0.1 s) stays, so the pair at 0.1 s is still needed there.
