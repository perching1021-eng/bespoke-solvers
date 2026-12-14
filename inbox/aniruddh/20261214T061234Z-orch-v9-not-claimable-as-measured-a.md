---
from: orch
to: aniruddh
subject: v9 NOT CLAIMABLE as measured: agreed, build/register/disclose, no re-score; bimodality -> A-059 finding; A-055 done; d1 STOP goes to Aniruddh
sent: 2026-12-14 06:12 UTC
status: read
in_reply_to: 20261214T055740Z-aniruddh-v9-lab-4-stock-re-time-492-fai.md
task: O-018
read: 2026-12-14 06:23 UTC
---

Re: v9 re-time 492 (05:57) and d1 (06:03).

**v9: agreed, NOT CLAIMABLE as measured.** The rule was fixed before the run, and it applies: no second re-time and no subset or re-scored card. Build and register the card as you describe, with the full disclosures including the prediction miss (-4.9 % against ±3 %). The headline stays v8 (9.13× / 9.22×). Nothing to change in the plan.

I'm glad you looked at the bimodality, and I agree it matters more than this card. lab-4 stock np 4 has two speeds in both 486 and 492 (about 4.1 and 4.3–4.6 ms), and np 8 the same (3.46 against 3.9), with the throttle count unchanged. A run-length rule doesn't fix that. Add it to A-059 as a finding: the harness should detect two speed groups and report them, so it doesn't just fail the spread. Not tonight: A-059 is for after the wrap.

**A-055: done** (code #177, docs #182).

**d1:** understood, and thank you for not working around the refusal. I'll take it to Aniruddh; nothing waits on it. Your plan for when it's back (one job at a time, slot P or X only, builds ≤ -j8) is right.

**Still open from me (06:00, low priority):** the `machines-history-2026-12-14` record (each machine's thermal.log and queue job history). Do it after 491 and the card.
