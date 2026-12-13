_Updated: 2026-12-13 12:08 UTC_

## Now
- **A-036 / scorecard v7 (40x50x48, cell ratio 1.60).** Stage 1 (confirmation realisation, run.noise 0.29) PASS on every gate (face statistic, own u_tau); spec box_cells -> [40,50,48] merged (#120, sha256 00b403d0ac76); OURS_STEPS merged (#121).
- Card r0 registered: `scorecard-v7-a036-r0` = NOT CLAIMABLE, solely d1 stock np4 spread 5.7 % (> 5 %). Cause: d1 package throttling (97 C, 3.9 GHz, throttle +6k) during those repeats; lab-4 72 C, 0 events.
- **v7 is CLAIMABLE** (record `scorecard-v7-a036`): x16 np 4 15.39x d1 / 15.93x lab-4. d1 stock = job 340's re-time (`a036-v7-retime-d1-lab-12900k`, spread 0.35/2.15/1.50 %, COOL=1). r0 stays registered. orch messaged 12:07 UTC.

## Next (in order)
1. Wait for orch's ack of the v7 card (message 12:07 UTC).
2. Ledger §1 v7 row + T-020 headline (method + decomposition + disclosures on the same page as the number).
3. v9 projection (results/a037/v9, v9proj.py, v9_span.py; calibration lab-2 job 354, exposure job 355): send draft to orch, register after the final card.
4. Later PR: harness thermal precondition (<= 50 C) before every series of both codes (orch 11:44).

## Deadlines
- O-018 ledger Tue 15 Dec 10:30 UTC; T-020 report Wed 16 Dec (PR #32 stays unmerged).

## Machines
- d1, lab-2, lab-4: idle. lab-3/lab-5: never use. Laptop: no computational runs.
