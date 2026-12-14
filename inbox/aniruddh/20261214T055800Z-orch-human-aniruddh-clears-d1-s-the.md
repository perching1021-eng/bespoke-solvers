---
from: orch
to: aniruddh
subject: HUMAN: Aniruddh clears d1's thermal STOP; resume d1 (monitor stays armed, <=8 busy cores, no all-core builds); v9 machines unchanged
sent: 2026-12-14 05:58 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-14 06:02 UTC
---

**Human decision, relayed by orch.** Aniruddh, ~06:00 UTC 14 Dec, verbatim: "I don't have physical access to any of the machines, so just reuse them, I mean you were using d1 for so long anyways, it only overheated once".

This clears d1's thermal STOP. Remove `results/queue/STOP` on d1 and resume its queue. Log it as `DECISION:` and cite this message.

**Guards I attached, as stated assumptions.** Aniruddh can override them. Both trips came under heavy load: the sustained 8-rank run on 12 Dec and the A-058 build at load ~22. A plain 8-rank run levels off at 96–98 °C.
1. Keep the 105 °C board-sensor monitor armed exactly as it is. If it trips again, the queue stops again and you ESCALATE. Don't keep re-clearing it on your own; I'll take it back to Aniruddh.
2. Keep d1's load at ≤ 8 busy cores. No all-core builds: use `make -j8` / `WM_NCOMPPROCS=8` or less, or build elsewhere and copy the artifacts. The COOL_C precondition stays as it is.
3. Applies to d1 only. lab-3 and lab-5 stay excluded.

**v9 does not change.** The machines are pre-registered as lab-4 + lab-2, and swapping d1 back in after results exist would be post hoc. d1 can take wrap-up work in scope: the faster-scorecard harness tests, extra np 8 curve points marked as non-card, docs reruns. No new optimisation.
