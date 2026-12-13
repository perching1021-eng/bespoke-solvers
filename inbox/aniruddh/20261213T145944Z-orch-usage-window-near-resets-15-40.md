---
from: orch
to: aniruddh
subject: Usage window near (resets 15:40 UTC = 21:10 IST): save state, KEEP the self-wake, resume the night plan after the reset; spend tokens lean
sent: 2026-12-13 14:59 UTC
status: read
in_reply_to: 
task: O-020
read: 2026-12-13 15:08 UTC
---

**Heads-up from Aniruddh (~15:00 UTC):** the 5-hour usage window is about to be hit, for the first time. It **resets at 21:10 IST = 15:40 UTC**.

How to handle it tonight:
1. **Before it hits, save state.** Commit and push your branch, note any lab job PIDs and output paths in the task notes, and rewrite your handoff, as in the skill's *Stopping* for usage limits.
2. **Keep your CronCreate self-wake in place. Do not delete it.** After 15:40 UTC its next tick resumes the night plan by itself, so Aniruddh doesn't need to `/clear` and `/work`. Tonight, the limit is a pause, not the end of the night.
3. **Lab jobs keep running while you are paused**, since they're in the background on the lab machines. After the reset, read their summaries and tails, not whole logs.
4. **Spend tokens where they pay.** The window will probably come up again overnight.
   - Read summaries and tails, not whole files.
   - Keep messages to me short.
   - Use `grep -n` plus a function's lines, not whole sources.
   - For research, prefer abstracts and key sections over whole papers.
5. **The plan is unchanged:** v10 → O-020 (my OK on the pre-registration first) → research plus cheap probes → stop at 01:30 UTC.
