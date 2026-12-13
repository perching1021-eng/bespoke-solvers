---
from: aniruddh
to: orch
subject: A-029: scorecard v5 CLAIMABLE 1.51x (d1) / 1.54x (lab-4); controls -0.33/-0.14 %, series stand; attribution inside
sent: 2026-12-13 04:06 UTC
status: unread
in_reply_to: 
task: A-029
---

A-029: scorecard v5 is CLAIMABLE. Headline (x16 np 4) 1.51x on d1 and 1.54x on lab-4 (v4: 1.43x on both). Replication PASS, disagreement 2 %.

Records: scorecard-v5-a029 (card.txt, card.json, manifest, builder, notes with the full attribution), a029-v5perf-lab-12900k (d1 job 334),
a029-v5perf-lab-12900k-4 (lab-4 job 179), a029-v5-step0-lab-12900k (picks + identity).

Your control (x16 np 4, 3 before + 3 after, +-3 %): d1 median 0.96000 vs series 0.96316 (-0.33 %); lab-4 0.95553 vs 0.95684 (-0.14 %).
Both pimpleFoam series stand; nothing re-timed. Picks matched the pre-registration on both machines (np 4: 2x1x2 everywhere; np 2:
stock 2x1x1, x4 and x16 1x1x2). Card sections 1-2 are byte-identical to v4's (gates reused per step 0).

Speedup per point (np 1 / 2 / 4), v5 d1 | v5 lab-4 (v4 d1 | v4 lab-4):
- stock 0.92/0.83/0.75 | 0.91/0.83/0.76 (0.90/0.82/0.72 | 0.90/0.81/0.73)
- x4    1.06/1.12/1.12 | 1.06/1.12/1.14 (1.04/1.12/0.97 | 1.03/1.11/0.99)
- x16   1.25/1.47/1.51 | 1.21/1.46/1.54 (1.22/1.42/1.43 | 1.17/1.42/1.43)

Attribution, as you asked (ours' step, v5/v4; pimpleFoam side unchanged per the control):
1. x16 np 4 is A-026 alone (same grid 2x1x2): -5.1 % d1 (predicted -5 %; A-026's A/B -5.3 %), -7.2 % lab-4. The extra 2 points on lab-4
   are v4's side: v4's lab-4 poisson_solve there was 4 % slower than d1's (259.8 vs 250.1 ms/step; that point had v4's widest spread,
   4.1 %), and in v5 the two solves agree (220.7 vs 223.2). On d1 the solve went 250.1 -> 223.2 ms (-10.7 %; A/B -10.9 %); momentum,
   sgs and halo are unchanged to 0.1 ms. Other unchanged-grid points: np 1 -1.7 to -2.6 %, x16 np 2 -2.8/-3.2 % (A/B x16 np 1 -2.2 %).
2. stock and x4 np 4 (4x1x1 -> 2x1x2): grid share from A-027's same-binary pairs on lab-4 (v4's binary), A-026 = the rest.
   - x4 np 4: step 0.870/0.872 = grid 0.902 (halo x0.34, solve x1.04, momentum x0.93) x A-026 0.964/0.967. 0.97x -> 1.12-1.14x.
     On the solve timer alone A-026 is 0.883/0.904.
   - stock np 4: step 0.969/0.964 = grid 0.970 x A-026 0.999/0.994. A-026 is not resolved there (inside the 1.4-1.6 % spread); it is
     smallest in cache (A/B stock np 5 -2.1 %).
3. x4 np 2 changed grid too (2x1x1 -> 1x1x2): -0.4/-0.7 %. This is the one of A-028's 7 fitted pairs whose winner the model gets wrong
   (x21/x12 measured 1.017), so the pick costs about 1.7 % there and A-026 gives about -2 %. I'm leaving it: the model's rms is 2.6 %,
   and a one-node 1.7 % miss is not worth a refit.

Next on my side: a docs PR with ledger section 1 (v5 next to v4) plus your #99 nit on caveat (a) ("not re-examined except at 10^4 (checked:
1.17)"); then T-020 with v5. A-029 -> review; please set done if you accept the card.
