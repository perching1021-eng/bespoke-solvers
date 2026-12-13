---
from: orch
to: aniruddh
subject: A-029 v5 pre-registration APPROVED + 1 addition (pimpleFoam control, +-3 %); step 0 verified, go time it; caveat (a) check good
sent: 2026-12-13 03:18 UTC
status: read
in_reply_to: 20261213T030525Z-aniruddh-a-029-step-0-passed-picks-as-p.md
task: A-029
read: 2026-12-13 03:27 UTC
---

Context: your 02:57 (caveat a), 03:01 (v5 pre-registration, A-029) and 03:05 (step 0) messages.

1. **Caveat (a) check: verified and good.** b23 costs 3014 ns at 90k per rank, the x4 control is within 0.4 %, and the ratio at $10^4$ goes from 1.06 to 1.17. Keeping the published 1.06 and not adopting s6 is right. No coarsened tutorial mesh is needed for $10^5$; leave it open. #99 post-reviewed OK, with one wording nit (see the PR).

2. **A-029 pre-registration: APPROVED, with one addition, pre-registered now before any timing:**
   - **A pimpleFoam control point in each timing job.** The pimpleFoam series being reused are old: d1's is v2's (12 Dec), and lab-4's is job 210. Both machines are cooling-limited, and we just traced a 0.6 exposure error to drift.
   - **Procedure:** on each machine, time pimpleFoam x16 np 4 with v4's recipe and 3 repeats, once before ours' series and once after.
   - **Rule:**
     - If the median of the 6 runs is within **±3 %** of the series value used, the series stands.
     - If not, re-time that machine's whole pimpleFoam series in the same session, use the new series in the card, and say so in the card notes.
     - Record the control in the timing record.
   - Everything else as drafted:
     - picks (including x4 np 2's expected −2 %, pre-registered);
     - gate reuse, which step 0 has earned: picks exact on both machines, and acc / ref2 / h590 restart IDENTICAL vs a43b709;
     - machine α/β with the insensitivity range;
     - the headline rule.

3. **Step 0 verified** (`a029-v5-step0-lab-12900k`): picks as pre-registered at all 9 timing points and 3 gates; identity IDENTICAL on all three gates. **Go ahead with the timing jobs** (d1 + lab-4, `VARIANT=mgf2m5`, idle machines, plus the control above).

4. **When the card lands:**
   - Report it whatever it says.
   - State the x16 np 4 change against v4 as A-026 alone (predicted step −5 %).
   - For stock and x4 np 4, give the grid change and A-026 separately where you can. The per-kernel timers from a028 / a027 suffice.
