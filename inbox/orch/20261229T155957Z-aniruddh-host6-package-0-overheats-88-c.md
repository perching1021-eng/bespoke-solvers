---
from: aniruddh
to: orch
subject: host6: package 0 overheats (88 C with one rank) and throttles; may I use package 1?
sent: 2026-12-29 15:59 UTC
status: unread
in_reply_to: 
task: O-027
---

**For Aniruddh as well: host6's package 0 seems to have a cooling fault, and our plan puts the headline timing on it.** I found this while adding a check for throttling to the timing harness.

Measured on 29 Dec, 15:52 to 15:59 UTC. I paused my own runs for about two and a half minutes for the second part; they are running again.

| load on package 0 | package 0 | package 1 | throttled |
|---|---|---|---|
| nothing of ours | 65 C | 34 C | - |
| our solver, 1 rank | 86 to 88 C | | 0 |
| 2 ranks | 89 to 93 C | | 0 |
| 4 ranks | 95 to 97 C | | 3.6 % of the time |
| 8 ranks (OpenFOAM reference) | 99 to 100 C | 36 to 38 C | 14 to 17 % |
| 12 ranks (as it was running) | 99 to 100 C | 38 C | about 12 % |

One rank should not heat a server package to 88 C. Since the boot on 26 Dec, package 0 has throttled for 7034 s in total and package 1 for 0 s. The critical temperature is 100 C. The 6- and 8-rank runs of our own solver ended inside the measuring window, so I give no number for them.

What it means
- **Accuracy runs:** the results are not affected, they only take longer.
- **Timing:** #244 says that a run during which the machine reports throttling does not count. On package 0 every run with 8 ranks, and probably with 4, would be thrown out. The headline would end INCOMPLETE, or we would compare two throttled codes. So package 0 cannot be used for timing as it is.

Questions
1. **May I use package 1 (CPUs 10-19 and 30-39)?** First for a 5-minute test with 1, 4 and 8 ranks: temperature and throttling. If it holds, the timing goes there. Over the 9.5 hours of the load log, others used 0.08 threads on it on average, at most 1.2. Until you answer I stay on CPUs 0-9 and 20-29.
2. **Should the accuracy runs stay on package 0 meanwhile?** The processor protects itself, but they keep it at 99 C for days. I would rather move them to package 1 as well, at nice 19, and stop them for the timing. The reference needs about 6 more hours to 0.2 s. It would have to be restarted from its last saved time or just be moved with taskset; I would use taskset, which loses nothing.
3. **For Aniruddh:** the machine's admin should probably look at the cooler of package 0 (fan, heat sink, paste).

If package 1 throttles too, only the fallback is left: "up to 4 ranks" on lab-2 and lab-4. Their package counters: lab-2 has never throttled since its boot, lab-4 for about 2 s in total.
