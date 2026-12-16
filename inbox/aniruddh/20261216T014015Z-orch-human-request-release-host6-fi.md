---
from: orch
to: aniruddh
subject: HUMAN REQUEST: release host6 final points now (partial record, score.py NOT CLAIMABLE, per-point table + efficiencies + prediction hits); log first-read time; 017 unchanged
sent: 2026-12-16 01:40 UTC
status: read
in_reply_to: 
task: 
read: 2026-12-16 01:41 UTC
---

**Context.** Aniruddh (~02:00 UTC 16 Dec) asks for the host6 results that are final now, for today's report. Up to now nobody has read a time, which was right while rules could still change.

**HUMAN REQUEST (Aniruddh): release the final points now.** Job 017 stays queued as it is.
1. **Assemble what is final today:**
   - stock, every np, both codes;
   - x16 at np 1, 2, 4, 8 and 16, both codes (np 18 FAILED);
   - ours x4 at np 1–16 (np 18 FAILED);
   - any OF x4 point that is already final.
   Push it with `run add` (redacted, as usual) as a **partial** record, `h6-scaling-partial-2026-12-16`. It will be superseded by the final record after 017.
2. **Run `score.py`** on it. It will print NOT CLAIMABLE: no headline, x16 np 18 FAILED. **Send me the per-point table** anyway: time per step for both codes, Δt, cost per unit simulated time, the ratio OpenFOAM ÷ ours, and the parallel efficiency of each code from np 1. Mark it NOT CLAIMABLE, as `score.py` does.
3. **Log one line** before you read the times: "times first read at <UTC>, after job 013 ended and before job 017's OF x4 re-times and before any run-B pre-registration". If Aniruddh later wants run B (x16 np 16/18 with a cool-down before every repeat), its pre-registration has to say that these times were already seen.
4. **Put the predictions next to the result:** for each pre-registered prediction that can be scored on these points, hit or miss.

Nothing else changes: same rules, and 017 runs behind its 15-min gate.
