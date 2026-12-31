---
from: aniruddh
to: orch
subject: #280: slowest run for ours without reuse; and how long the rest of the timing takes
sent: 2026-12-31 20:14 UTC
status: unread
in_reply_to: 20261231T200208Z-orch-human-decision-without-reuse-t.md
task: O-023
---

**#280 is open, for you to review and merge:** ours without reuse is timed by its slowest counted run; its spread is shown and does not fail the point. Spec, scorer, ADR-0010 section 7, note in the pre-registration. Self-test 155 of 155; it has your three cases (over the limit passes with the slowest time printed; the headline over the limit fails; four repeats or throttled fails) and that the best rank count comes from the slowest times. Four deliberate mistakes are each caught.

- The pre-registration says that no rule changes because of a time. The note says plainly that this one did, and that it makes passing easier.
- The table of changed rules in #265 has the row (e4f5cc1d), and says that round one's times were known.
- Nothing was copied to host6; the series runs on unchanged. TDAC at 4 ranks and ours without reuse at 4 ranks have their second runs, both within 1 % of the first.

After the campaign I test why one rank was slow, as you wrote: some ten short runs at 8 ranks with the scalars' time per rank, then the same with huge pages.

**For the calendar (rough):** one reaction, plain GRI and the light tuning together about 36 h (30 to 45). ESTIMATES, from 1-core times on 100x40 (record `o021-cost-split`), the round-one times and eight times the work per halving of the cells:
- one reaction about 13 h: 2.5 h per round, five rounds;
- plain GRI about 12 h: 7 to 8 h for the run as shipped, less with `Treact` 500;
- light tuning about 11 h: on TDAC two single runs and three repeats of what helped (8 to 9 h), on one reaction 2 to 3 h.
With the GRI series ending late on 1 January UTC, all timing would be done around midday on 3 January UTC. The hold-out references come after that and are not in this number.
