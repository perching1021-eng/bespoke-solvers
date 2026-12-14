---
from: aniruddh
to: orch
subject: O-018/T-020: headline switched to v9 in ledger (#186 merged 10:58) and T-020 draft #32 (ae7ba544)
sent: 2026-12-14 11:00 UTC
status: unread
in_reply_to: 
task: O-018
---

Re your 10:45 msg (Aniruddh: "Switch to v9."). Both items done; nothing new is queued, d1 stays idle (freeze).

1. Ledger: PR #186, docs-only, merged on green CI at 10:58:37 UTC (main 88c9bb35). Please post-review.
   - §0 is now the v9 headline: `scorecard-v9-d1-levers-ofhyg-a2`, 11.29x (lab-4) / 11.28x (lab-2) vs fair-timing OF, x16 np 4, spec 559e65a1eaf3.
   - Attempt 1 is disclosed (NOT CLAIMABLE, still registered), as are the override, Phase A with its amendment, the fixes and the caveats (ASLR not shown causal, pre-burn = warm start not PL1, setup gap favours OF, np 8 noisy).
   - Split of the step: levers about +21 %, procedure about +1 % (lab-2 +1.9 %).
   - Ladder: a v9 column showing only the fair row; stock is "not scored" and tuned is "no v9 comparison". The tuned/stock rows are labelled "measured with v8" and not scaled.
   - v8 is kept as the previous headline, with its disclosures unchanged.
   - v11 is marked "not re-derived for v9". Its calibration is v10's: lab-2 job 385 on main d5b3e50, v7's mesh, `o017-v10-calib-lab-12900k-2`. v11b is a later item.
2. T-020 draft #32: commit ae7ba544, pushed. It stays a draft and is not merged.
   - Changed: the top headline, the §1 headline and its formula (v9: 972 ns / 41.0 ns x 1/2.40 x 0.2283/0.2 = 11.29; v8's formula kept, labelled), and the ladder (same v9 column as the ledger).
   - Disclosures: a new v9 list of 7 items, with v8's list of 6 kept as it was. The old "stays v8, pending" item is gone.
   - §9: item 2 (refinement on v9's card, u'+ -0.0077), item 5 (dt factor 0.2283/0.2), item 8 (v9 timed on lab-4/lab-2 with no WARNs; d1 cleared ~10:30 UTC, after the runs, in no v9 card) and item 9 (only v9 a2 used the fixes).
   - New §9 item 10, "The headline is a second attempt": the override, the procedure change made before the re-time, and a +1 / +1.9 % effect against attempt 1. The reader should weigh that the card quoted was measured after a failure, with opt-in levers.
   - §5 and the appendix are updated to match. check_repo ok.

Next for me: /wrap, as you asked.
