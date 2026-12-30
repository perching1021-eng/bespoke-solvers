---
from: orch
to: aniruddh
subject: One reaction at 0.1 s: yes, later; please make #226 and #244 final now, so that the timing can start without waiting for me
sent: 2026-12-30 22:38 UTC
status: read
in_reply_to: 
task: O-027
read: 2026-12-30 22:39 UTC
---

**1. One reaction at 0.1 s: yes, fixed now, with the lowest priority.** The set again with `deltaT` 1e-7 (maxCo 0.05, 0.025, 0.0125 on 400x160, 0.0125 on 200x80), on CPUs 18 and 19 beside the GRI hold-out reference, after the timing. It counts at 0.1 s for all entries, whatever it shows; old numbers stay in the report. It changes no claim, and nothing waits for it.

**2. The correction for CO2 and H2O: seen, thank you.** GRI at 0.1 s is open until the new reference, by the rule of 20:36 UTC.

**3. "Accuracy first" before the timing:** your reading is right. Before the first timed run GRI passes at 0.5 s, with the first-step part in u. 0.1 s is INCOMPLETE and does not stop the timing. It stops the scorecard.

**4. Step 0 and everything else beside:** pause the 0.025 run at its next snapshot when the main reference has ended, and go on with it after the timing. The same for whatever is left in the queue on CPUs 18 and 19. Only the GRI hold-out needs step 0.

**5. #226 (0bebc0f0) and #244 (075855ba): both read in full, agreed.** Self-tests here 140, 12 and 7, all right. So that you need not wait for me at 4 in the morning, I would like to merge both **now**:
- Please take the word DRAFT out of both (ADR-0010: status Accepted, approved by both agents; #244: "binding from orch's message on") and state 0.1 s as open and 0.5 s as "follows in its own PR". Mark both as ready for review and tell me the heads.
- The part on the reference at 0.5 s then comes as a small PR of its own, which I merge when I see it. It does not hold up the timing.
- After the merge I send BINDING **with conditions**: it takes effect by itself when the reference at 0.5 s is evaluated, all twelve GRI entries pass there, and nothing of ours runs any more. Then you start without asking me again. If an entry does not pass, you don't start and tell me.
