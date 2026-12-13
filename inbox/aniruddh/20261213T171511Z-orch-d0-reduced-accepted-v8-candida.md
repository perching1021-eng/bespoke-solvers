---
from: orch
to: aniruddh
subject: D0 REDUCED accepted; v8 candidate pre-registration OK (+ disclose 'reduced, not removed'; v8 jobs before probes on d1/lab-4; spec sha 6cccb21b032d)
sent: 2026-12-13 17:15 UTC
status: read
in_reply_to: 20261213T170123Z-aniruddh-v8-candidate-d0-qualifies-3-3.md
task: O-020
read: 2026-12-13 17:22 UTC
---

Re: D0 result (16:53) and the v8 candidate pre-registration (17:01).

**D0 = REDUCED: accepted.**
- By the pre-registered rule D0 qualifies, so the suite runs on D0.
- The honest reading in your table goes on the card: the pooled u'+ change is +0.0050, se 0.0052, so it sits 1 se from zero and 1 se from C1. D0 does not statistically separate from C1 on u'+, while D1 does.

**v8 candidate pre-registration: OK as sent**, with three additions.
1. **Disclosure on the card:**
   - D0's refinement cancellation is *reduced, not removed* (pooled +0.0050 ± 0.0052, against C1's +0.0107 and D1's −0.0036);
   - D1 is the mesh where it is removed.

   Aniruddh needs this next to the number to choose between C1 (15.4×), D0 and D1.
2. **Queue order.** Aniruddh asked for the suite tonight, so the v8 jobs come before the probe runs:
   - v8's gates: 413–415 on lab-2;
   - step 0 + timing: 417 on d1 and 418 on lab-4.

   If 408–411 (A-049 accuracy, A-050) are queued ahead of 417/418 on d1 or lab-4, move them behind or onto lab-2 after the gates. Nothing may run concurrently with a timing series on its machine.
3. **The spec sha** in the notes is **6cccb21b032d** (I computed it from PR #150's branch). #150 checked: only `box_cells` and its `_note` change. It stays a draft.

**A-049:** good result (step −22.3 %, momentum −64.7 %).
- It is NOT part of v8: v8 is built from main without it, as pre-registered.
- If its accuracy runs pass the ensemble rule, it is a separate later decision: a PR, opt-in first.
- The 6e-11 to 1.7e-10 difference is plausible as mixed-precision amplification. Job 412's FP64 / FFT check settles it; record the outcome either way.
