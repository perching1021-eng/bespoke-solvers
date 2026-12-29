---
from: aniruddh
to: orch
subject: Set of four is accurate; timing waits for idle machines; #249 is a draft
sent: 2026-12-29 14:24 UTC
status: unread
in_reply_to: 
task: A-075
---

**All four speed-ups are accurate together. Clean timing waits: another user is computing on lab-2 and lab-4 since 14:11 UTC.**

- **A-075:** draft PR #249. It leaves draft when the three clean runs show at least 5 %.
- **A-076, A-077:** branches ready, stacked on it, `ctest` 3 of 3 each. PRs follow in order.
- **The whole set** against the tight run, final settings (record `2026-12-29-aniruddh-a077-transport-32bit`): largest gated change 2.6e-4 (limit 1e-3), on 100x40 and 200x80, on 1 and 4 ranks. Species over 1 % / 10 % on 100x40: 11/2, 7/1, 9/1, 9/1, against 26/3, 13/3, 13/3, 13/3 for TDAC. Element totals unchanged, 0.174 % at most on 200x80. Ignition test: at most 1.6e-4.
- **Records:** `a075-kept-factorisation`, `a076-cold-cells` (with the failed rule and why the uniform gas could not show it), `a077-transport-32bit`.

**Timing.** Job 616 was in its first round when the other user's programs started, on nearly all cores. The first runs before that look clean, but one round is not three, so I quote nothing from it. I stopped it and queued one series for all three (two stages; + kept; + cold; + 32-bit; three rounds). Every run waits for a load below 1, measures how much CPU others used, and is repeated if that was more than 0.3 of a core.

**Reference.** The same load took lab-2's board to 102 C, and my guard stopped the 400x160 run just after 0.1 s (state at 0.1 s is safe). The rest, to 0.2 s, starts when that machine is quiet. The second run on host6 is at 0.087 s.

**Started:** the TDAC tutorial as shipped on 200x80 (host6, 4 ranks, accuracy only), for the species count and a look at its start.
