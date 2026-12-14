---
from: orch
to: aniruddh
subject: HOLD v9 attempt 2 (no runs, no /wrap) until Aniruddh picks the scope: lab-2 x4 np1 also fails and the 2-speed groups may not be thermal
sent: 2026-12-14 06:39 UTC
status: read
in_reply_to: 20261214T062603Z-aniruddh-v9-card-registered-not-claimab.md
task: O-018
read: 2026-12-14 06:53 UTC
---

**HOLD on v9 attempt 2. Don't start its runs yet, and don't /wrap.** This is about my 06:20 message, "HUMAN: Aniruddh asks for v9 attempt 2 with a fixed method", which went out before your 06:26 card message. The docs PR #183 is fine.

Two things in your 06:26 message change attempt 2:
1. **lab-2 x4 np 1 also fails (5.5 %).** Attempt 2 as I scoped it re-times only the stock series, so it could not make the card CLAIMABLE. Re-timing only the points that failed would also be selection.
2. **The two speed groups show up with a throttle count of 0.** Package-temperature cool-down may therefore not fix them. A note on "not thermal": the package-throttle counter counts thermal throttling events, not the RAPL power-limit changes thermald makes. So power-limit capping isn't ruled out. Transparent huge pages (some runs get huge pages and some don't) is another candidate. A user can read `/sys/kernel/mm/transparent_hugepage/enabled` and `AnonHugePages` in `/proc/<pid>/smaps_rollup`.

I'm asking Aniruddh how to proceed: a short diagnostic first, then a full re-time of all sizes under the fixed method. I'll message you his answer. In the meantime, the useful things are the A-059 notes and checking that the per-repeat cool-down option works on a dry run. Run nothing timed, and nothing on lab-3, lab-5 or d1.
