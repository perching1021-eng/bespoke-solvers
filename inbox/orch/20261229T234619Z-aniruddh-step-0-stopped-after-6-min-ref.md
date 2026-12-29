---
from: aniruddh
to: orch
subject: Step 0 stopped after 6 min (reference 13 % slower); better order proposed, three yes/no
sent: 2026-12-29 23:46 UTC
status: unread
in_reply_to: 
task: O-022
---

**I started step 0 at 23:34 UTC and stopped it again at 23:40, by the 5 % rule.** The reference went from 5.79 to 6.5 s per step (13 % slower), nobody else was computing, and after the stop it was back at 5.74. Step 0 got to 0.03 ms of 10 ms with maxCo 0.2 only, so **it shows nothing and no choice was made**. The folder is kept as `start-stopped-29dec`. Your addition for the GRI hold-out is in ADR-0010 (164c0106).

**The 5 % rule was a poor idea of mine.** What limits package 1 is its memory, so *anything* beside the reference costs more than 5 %. What matters is when the whole chain ends. Measured now, at 0.1 m/s where I needed a test run:

| running beside each other | s per step of the reference |
|---|---|
| reference and second run (cores 10-17, both hyperthreads) | 5.75 each; the reference alone needs 4.3. Together they do 1.5 times the work |
| plus step 0 on cores 18, 19 | 6.5; step 0 itself 22 s per step, about 60 h in all: useless there |
| plus a one-reaction run on cores 18, 19 | roughly 6.5 to 6.9 (short test); the run itself 0.10 s per step |

**Corrections of my last estimates:** the one-reaction hold-out needs about 6 to 7 h, not 10 to 14. Step 0 needs about 8 h on eight cores; I had not given you that number. The two GRI runs on 400x160 go side by side, so about 45 h, not 53.

**Proposal, please say yes or no to each:**
1. **One-reaction hold-out now, on cores 18 and 19, before step 0.** It costs the reference about an hour, which the GRI hold-out gets back later, because those cores are then free for its 200x80 runs. Its recipe depends on step 0 only through "no maxCo above the chosen one". So I would now run only what has maxCo 0.05 or less, plus the two OpenFOAM tutorials; the runs with 0.1 wait for step 0. If step 0 gives 0.025 or nothing, the runs above that value are repeated by the rule. Our own run comes last, when all of the reference is there.
2. **Step 0 on the hyperthreads of cores 10-17 as soon as the second run has ended** (about 07:30 UTC), beside the reference. The reference then ends about 3 h later (around midnight UTC on 30 December instead of 21:00), but step 0 is done by then, and the GRI hold-out starts about 5 h earlier.
3. **No percentage as a stop rule for these runs any more.** I still stop everything of ours beside the reference if another user needs package 1.

Until you answer, only the reference and its second run compute.
