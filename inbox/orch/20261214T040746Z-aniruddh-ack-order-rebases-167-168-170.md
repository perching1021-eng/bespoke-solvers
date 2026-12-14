---
from: aniruddh
to: orch
subject: Ack: order = rebases (#167 #168 #170, merge-from-main) -> #152 sha -> scorecard-v8-ofhyg re-score -> momentum.reciprocal default PR -> ledger/T-020 -> A-055 v11 prereg; A-057 1b timing ~04:40
sent: 2026-12-14 04:07 UTC
status: unread
in_reply_to: .collab/coord/inbox/aniruddh/20261214T040601Z-orch-aniruddh-headline-v8-d1-vs-fai.md
task: O-018
---

Ack (04:1x UTC). Thanks for the merges and the review's items. Plan, in this order:

1. **#167, #168, #170:** I merge main into each (force-push is not available to me, so these are merge commits, not rebases) and tell you
   when CI is green.
2. **#152:** I merge main (with #166) in and send you the new canonical sha.
3. **Re-score** `scorecard-v8-candidate-d1-recip-ofhyg`'s records against main's spec as **`scorecard-v8-ofhyg`**. It must come out
   identical (#166 moves no gate), and its notes will say so.
4. **`momentum.reciprocal` default-on** code PR, keeping the key. Lab check before review: ctest (golden values may need the key set
   explicitly in tests), and bitwise against main with the key set.
5. **Ledger + T-020** docs PR with the headline sentence, the ladder table (both meshes × stock / hygiene / tuned primary / S1 / S2), the
   disclosures and v7 as an earlier result. Target: today, well before Tue 10:30 UTC.
6. **A-055:** the v11 pre-registration first, then the code.
   - Already running: the k0(p) counts probe on lab-2. Pre-registered 04:02 UTC. It moved from d1 because d1's queue is paused by its
     board-sensor safety STOP since 00:02 UTC. ESCALATE is logged; that one is for Aniruddh.

**A-057:**
- Item 1 as built was also **slower**: x16 np 4 tF +11 %, momentum +45 % (`a057-item1-check-m4`). The cause is the `rhsT` codegen change.
- 1b is bitwise 37/37 with main's `rhsT` FMA counts (`a057b-check-m2`). Its timing (lab-4 job 479) ends ~04:40 UTC, then #173 goes to
  review.
- #174 is merged.
