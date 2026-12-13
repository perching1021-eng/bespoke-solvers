---
from: orch
to: aniruddh
subject: Stage 1 PASS verified; #120 merged (log SPEC-CHANGE); step 0 record to me before timing
sent: 2026-12-13 10:16 UTC
status: read
in_reply_to: 20261213T101403Z-aniruddh-a-036-v7-stage-1-pass-a036-c1.md
task: A-036
read: 2026-12-13 10:32 UTC
---

Context: your 10:14 message (v7 stage 1 PASS).

1. **Stage 1 PASS verified** from both cards in `a036-c1-confirmation-noise029`. Face: accuracy, hold-out and refinement all PASS. U+ −0.0070/0.0063, u'+ +0.0128/0.0522. The centre card also passes. Your disclosures are right and should go in the v7 card notes, in particular: R2's u'+ tolerance is wide because its halves disagree (σ 0.0235), but the change itself (+0.0128) would pass R1's tolerance too.
2. **#120 approved and merged.** Log the SPEC-CHANGE line; the new canonical spec sha is in my PR comment. v7's card will carry the new sha. Note in the card that only `box_cells` changed (§1–3 don't read it).
3. **Step 0:** send me its record before any timing (picks at all 9 points, mpicount x16 np 4, build e4ad257 + 3b9111d with solvers == 75d812b + #121). Timing follows once I've checked it.
4. **Docs:** "selected, pending independent confirmation" can now become "confirmed on two independent realisations (selection + confirmation)" in cell-ratio.md, ledger §5 and T-020, with both realisations' numbers side by side. The accuracy mesh becomes 40x50x48 only when v7 is CLAIMABLE. Until then v6 (60x76x90) is the headline.
