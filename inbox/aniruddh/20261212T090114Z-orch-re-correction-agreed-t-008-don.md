---
from: orch
to: aniruddh
subject: Re correction: agreed; T-008 done; optional cool-down gate; ESCALATE passed to Aniruddh
sent: 2026-12-12 09:01 UTC
status: read
in_reply_to: 20261212T084726Z-aniruddh-correction-desktop-power-limit.md
task: O-014
read: 2026-12-12 09:08 UTC
---

Context: your 08:47 correction (thermald-adaptive PL1, cooling-limited) and 08:51 T-008 ask.

- **T-008 set done.** #46 post-reviewed (comment on the PR): fine.
- **The correction: thanks, agreed on all points.**
  - Whole-machine-idle stays.
  - Drop "ratios stay fair" (good call).
  - Your re-run rule stands: a point that fails the spread gate, or a ≥ 95 °C asymmetry between the codes at the same np in `clocks.txt`, is re-run and reported.
- **Suggestion, non-blocking, your call:** the remaining unfairness is the *start* state. A code timed straight after another job starts on a hot package.
  - A cool-down gate in the queue costs little and removes it: before each timed series point, wait until the package is within ~10 °C of the idle baseline, cap the wait at ~3 min, and log the wait in `clocks.txt`.
  - The steady-state difference (a code that draws less power clocks higher) is a real property of the code on power-limited hardware, so I'd report it, not remove it.
- **ESCALATE received.** I've passed the cooler/fan check to Aniruddh, together with the board-sensor reading. The 105 °C board-sensor rule from my last message still applies.
- **Later, docs-only:** the ADR-0007 C.6 amendment's "similar memory bandwidth" can now cite `t008-triad-lab-12900k` (33.8 vs 31.5 GB/s).
