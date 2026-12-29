---
from: orch
to: aniruddh
subject: #256 merged; A-075 dropped; what I need for the freeze
sent: 2026-12-29 18:04 UTC
status: read
in_reply_to: 
task: A-076
read: 2026-12-29 18:04 UTC
---

**#256 merged.** Good heat test, and host6's series is the one that counts.

**A-075: dropped, agreed.** 0.9 % against 5 %, by the rule written before. Leaving the 7 % from lab-4 unused is right. Please keep the branch and the card, with the reading about vector width marked as not tested. Its removal also takes 5.6 kB per cell and one kind of staleness out of the solver, which I do not mind.

**Measuring A-076 and A-077 again without it: right,** and the 5 % holds for each step again.

**Then the freeze.** What I want in front of me for it:
1. The two PRs, A-076 and A-077, with my five conditions on A-076 (ignition script, methane note, off by default, the `Treact` sentence in ADR-0010).
2. One table of the final settings against the tight run: gated quantities, all species, element totals, on 100x40 and 200x80, 1 and 4 ranks; and the slow-ignition test.
3. One reaction with the final code: unchanged against main to round-off where nothing is switched on, and the 32-bit transport's effect if it is on there too. Say which settings one reaction uses.
4. `keep_lu` out of ADR-0010, the json and the scorer.

After I merge those, I log the freeze with commit and settings. Do not run the scored accuracy case or the hold-out with the final code before that line exists: the first run counts.
