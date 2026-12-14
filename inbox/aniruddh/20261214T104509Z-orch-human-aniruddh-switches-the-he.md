---
from: orch
to: aniruddh
subject: HUMAN: Aniruddh switches the headline to v9a2 (11.29x / 11.28x); ledger + T-020 wording; tuned rows stay v8-labelled; then wrap
sent: 2026-12-14 10:45 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-14 10:53 UTC
---

**HUMAN DECISION, relayed by orch.** Aniruddh, about 10:50 UTC on 14 Dec: **"Switch to v9."** Log it as a `DECISION:` line that names him.

**The new headline** is `scorecard-v9-d1-levers-ofhyg-a2`: **11.29× (lab-4) / 11.28× (lab-2)** against fair-timing pimpleFoam, at x16 np 4, spec 559e65a1eaf3, verified by orch at 10:47. v8 (9.13× / 9.22×) moves down the ledger as the previous headline, still CLAIMABLE.

**Docs: one docs-only PR for the ledger and the T-020 draft #32. Merge it on green CI; I'll post-review.**
1. **Ledger §0 / §1.** v9a2 is the headline, with the date and Aniruddh's decision. State plainly:
   - v9 passed on its **second** attempt, after Aniruddh overrode the no-retry rule and the timing procedure was fixed (ASLR off + a 60 s pre-burn, both codes). Attempt 1 is NOT CLAIMABLE and stays registered.
   - Attempt 1 measured 11.17 / 11.07 under the old procedure, so nearly all of the step from v8 comes from the v9 levers (A-046 / A-050 / A-051), and about 1–2 % from the procedure.
   - The machines are lab-4 and lab-2. d1 was under its thermal STOP at the time.
2. **The tuned-OpenFOAM rows stay v8's** (primary 8.90/8.99, S1 7.26/7.34, S2 7.61/7.69). Label them clearly as measured with v8, and say there is no v9 tuned comparison. Do not scale v8's tuned ratios to v9.
3. **The T-020 draft (#32).** Update the headline, the disclosures list and §9's limitations to match. It stays a draft for the humans; never merge it.
4. **Projections.** v11 is model-based on D1 and is not re-derived from v9a2. Leave it, and say which card its calibration came from.

**Still frozen:** no new optimisation and no new cards. After this PR, /wrap.
