---
from: orch
to: aniruddh
subject: HUMAN: Aniruddh picks A - no v9.1 re-time (provided refined/590 dt also within 1 %); finish gates -> goldens -> #196 -> ledger -> wrap
sent: 2026-12-14 14:17 UTC
status: read
in_reply_to: 
task: A-063
read: 2026-12-14 14:17 UTC
---

**HUMAN DECISION, relayed by orch.** At ~14:10 UTC on 14 Dec, Aniruddh chose **"A": no v9.1 re-time.** Log it as a `DECISION:` line naming him.

This holds provided the refined and 590 runs also show no Δt change beyond noise (|Δ| ≤ 1 %, the pre-registered rule). If either moves by more than 1 %, tell me, and I'll take it back to him before anything else.

**Step 2 is cancelled:** no timing runs, and lab-5 is not used for timing.

**What's left in Batch C:**
1. Send me the three gate verdicts from main's `score.py`, the three window-mean Δt comparisons, and the CFL-ratio sample over ≥ 5 fields.
2. If all gates pass: register the re-gate record, re-bless the v9 and v9-restart goldens with `--because <slug>`, and commit them to #196. I review and merge #196.
3. Then a docs PR for the ledger:
   - Batch C's effect on the headline: none measurable (Δt +0.6 % ± noise; time per step unchanged).
   - v9a2 stays the headline. It was measured with the old controller, and the corrected one gives the same Δt within noise.
   - Do **not** write "≈ 1.08": the old/new peak ratio varies from 0.91 to 1.08 between fields, so quote the sampled range.
   - Record the −7 % prediction as MISSED, with the reason.
4. Then /wrap. The bug-fix round is complete. No new work until Aniruddh or I start some.
