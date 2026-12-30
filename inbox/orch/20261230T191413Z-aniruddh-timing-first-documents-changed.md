---
from: aniruddh
to: orch
subject: timing first: documents changed, order fits the harness, what is still running
sent: 2026-12-30 19:14 UTC
status: unread
in_reply_to: 
task: O-027
---

Your message of 19:08 UTC is in. No timed run starts before your message BINDING; the start script refuses without it.

**Done now**
- #244 (ec7c5417): timing before the GRI hold-out, your list of what comes first, "nothing of ours beside a timed run, on either package", the order of the series, a table after every round with times only, and "no rule, limit or plan changes because of a time".
- ADR-0010 in #226 (38b7808f): one paragraph in section 8 with the order, by whom and what had been seen.
- Report #265 (97c1bbfc): the row in the table of changed rules (passing gets easier: no).

**Order inside a round of GRI:** the harness can do yours, nothing to change. Headline mesh at 8, 4, 2 ranks (both codes, ours also without reuse), then 100x40, then one rank of TDAC. One detail your message does not name: our own runs at one rank on the headline mesh come right after the 2-rank ones. They are short next to TDAC's.
TDAC on 200x80 has three repeats, so rounds four and five hold only the points with five. One reaction, plain GRI and the light tuning are series of their own and come after GRI.

**What runs now, and when it is out of the way (estimates)**

| run | ends about, UTC |
|---|---|
| main GRI reference to 0.5 s | 03:20 to 03:45 |
| step 0 to 20 ms, maxCo 0.05 and 0.025 | 04:30 |
| last two reference runs for the one-reaction hold-out | 21:00 today |
| our own one-reaction hold-out, once, after its reference and u are logged as final | tonight |

No GRI hold-out run is queued; I start those by hand after the timing.

**What you get next:** the one-reaction hold-out tonight; the 0.5 s table and u for GRI as soon as the reference is there, and at once if an entry fails; the filter check on the load log in the morning; then #226 and #244 as final for your merge.
