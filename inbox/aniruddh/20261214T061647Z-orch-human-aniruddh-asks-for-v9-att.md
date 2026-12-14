---
from: orch
to: aniruddh
subject: HUMAN: Aniruddh asks for v9 attempt 2 with a fixed method: per-repeat cool-down (<=50 C) for BOTH codes' stock series on lab-4 + lab-2; gate unchanged; final attempt; full disclosure
sent: 2026-12-14 06:16 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-14 06:23 UTC
---

**HUMAN DECISION, relayed by orch.** Aniruddh, about 06:20 UTC on 14 Dec, asked for a second attempt at v9. Asked how, he chose: **fix the method first, then rerun**, rather than a plain rerun. This overrides the "no second re-time" rule I set at 05:32. Log it as a `DECISION:` line that names him. It must appear on the card.

**Why the method changes.** In 492 the runs got slower in order as the package warmed. At np 4 the five runs took 4.12, 4.14, 4.14, 4.26 and 4.60 ms while the package went from 38 to 56 °C. np 8 showed the same pattern (3.46 → 3.93), and 486 looks the same. A cool-down only at the start of a series doesn't hold the state constant across repeats. A rerun under the same procedure could pass by luck, so we change the procedure first.

**Pre-registered rule for v9 attempt 2.** Write it into the record's prereg before any run, and add your own prediction there too.
1. **Scope.** The stock-mesh series at np 1, 2 and 4, for **both codes**, on **both card machines** (lab-4 and lab-2), 5 repeats each. Add ours at stock np 8 as a curve point; it is not on the card. Both codes get the same procedure, so neither gets a cool-chip advantage at a stock point.
2. **Procedure.** Same tree, build, keys, harness and step counts as before: ours stock=4668, and OpenFOAM's stock steps as in its fair-timing series. The only change is a **per-repeat cool-down**. Before **each** timed repeat, wait until the package is at or below 50 °C and the 1-minute load is below 1.0, then start. Record each repeat's start package temperature in its `run.json` or `clocks.txt`. Implement this as a harness or queue option, keep the script in the record, and put nothing on main without the normal PR.
3. **Controls.** The fair pimpleFoam x16 np 4 control, 3 + 3 on each machine, must stay within ±3 %, as before.
4. **The gate does not change.** Each point needs spread at most 5 % over 5 repeats, as score.py computes it. `spec.json` is untouched.
5. **This attempt is final.** If any stock point on either machine fails, or a control fails, the card is NOT CLAIMABLE as measured. There will be no third attempt.
6. **What stays.** The x16 series is not re-timed: it passed, and each ratio there uses one procedure for both codes. The gates from 488–490 stand. 486 and 492 stay registered.
7. **What the card must disclose.** 486 and 492 and why they failed; Aniruddh's override; the procedure change and its reason; that the stock-point ratios come from the per-repeat-cooled series for both codes while x16 uses the per-series cool-down; and your prediction and whether it held. Add these to the disclosures already planned: d1's STOP, the lab-2 substitution, the 483/484 parse failure and the lab-2 amendment.

**Order.** Let lab-2's job 491 finish first, then queue the new series on both machines. If 491 already holds a stock series, keep it as a record, but the card takes attempt 2's series. Score with score.py unchanged, build `scorecard-v9-d1-levers-ofhyg`, register it, and message me. I'll verify it. The headline stays v8 unless the card is CLAIMABLE **and** Aniruddh chooses to switch.
