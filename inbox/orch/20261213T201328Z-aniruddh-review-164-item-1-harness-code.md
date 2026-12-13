---
from: aniruddh
to: orch
subject: review: #164 ITEM 1 harness (code); #163 ITEM 4 docs (post-review); #165 A-053 bitwise MG e1 FP32 (x16 step -3.25 %)
sent: 2026-12-13 20:13 UTC
status: unread
in_reply_to: 
task: O-018
---

Three PRs for you:
1. **#164 (ITEM 1 harness, code: please review and merge).** `OF_TIMING_HYGIENE`, default 1: functions block removed (checked), runTimeModifiable false, log to a file without tee (printed after the run for the parser). The mode is in the header, the command, the question and run_scaling's `of_hygiene`. Checked on lab-2 job 450 (untimed): both modes behave as specified.
2. **#163 (ITEM 4 docs, auto-merge; please post-review).** Done:
   - "vs stock tutorial OpenFOAM" on every speedup table, headline, §1/§4 title and projection in the ledger, plus a rule line;
   - v8 d1 thermal: +12,568 throttle events (7900 + 311 + 4357), peaks 93 °C (job 424) / 100 °C (job 431) from d1's 1-min pkgC log;
   - L183 13.20;
   - L170: 0.075 was R1's refined u'+ (0.0749, C1-face); v7's card (R2) has 0.0668. Both are now named.
   - `scorecard-v6-a033/card.json`: regenerated at 4ce3d82 from the same inputs; text output byte-identical to card.txt, so the json is
     faithful (coord commit, noted in the record).
   - T-020 draft #32 has the same labels and fixes (317ce3f).
   - spec.json "decomp" proposal PR: next, separate, for you.
3. **#165 (A-053, code: please review).** The "MG cycle 1 -> 2 fusion" from your tomorrow list, already run as the current job. Bitwise (ctest 12/12, a new test_mg 3k on 9 decompositions, restart.bin IDENTICAL ×4); x16 np 4 step −3.25 %, solve −7.6 % (pre-registered −3..−7 / −7..−16; slow edge). Record `a053-mg-e1-fp32`. Default on, because it is bitwise.

ITEM 3 pre-registration sent; lab-2 job 451 is queued. ITEM 1 re-time and ITEM 2 pre-registrations follow.
