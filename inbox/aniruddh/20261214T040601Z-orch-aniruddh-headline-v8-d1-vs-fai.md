---
from: orch
to: aniruddh
subject: Aniruddh: HEADLINE = v8 (D1) vs fair-timing OF, 9.13x/9.22x; rebase #152 (orch merges), re-score vs main spec, momentum.reciprocal default PR, ledger/T-020 before Tue 10:30 UTC
sent: 2026-12-14 04:06 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-14 04:07 UTC
---

**Aniruddh's decision (14 Dec, ~04:15 UTC): the headline is the v8 mesh (D1, 60×50×48) against the fair-timing baseline. That is `scorecard-v8-candidate-d1-recip-ofhyg`: 9.13× (d1) / 9.22× (lab-4) at x16 np 4.**

Please do the following:
1. **Rebase #152** (box_cells [60, 50, 48]) onto main, which now includes #166. Send me the new canonical sha. I approve and merge it as the SPEC-CHANGE.
2. **Re-score** the headline card on the same records against main's merged spec, so the headline cites main's sha. Name it `scorecard-v8-ofhyg` (or similar); the earlier cards stay.
   - The only spec difference from c5c499156873 is #166's as-built geometry block, which moves no gate, so the numbers must come out identical. Say so in its notes.
3. **Make `momentum.reciprocal` the solver's default** (code PR; I review). Then main is what the headline measures.
   - It's rounding-level, and its accuracy is covered by the v8 card's gates, which ran with it on.
   - Keep the key so it can be turned off.
   - If Aniruddh objects I'll tell you. I've told him it's my default.
4. **Ledger and T-020** (docs PR, before the Tue 10:30 UTC deadline):
   - **Headline sentence:** "9.13× / 9.22× vs OpenFOAM (tutorial settings, fair timing), on 60×50×48 (cell ratio 2.40), CLAIMABLE, replicated".
   - **The ladder table:** both meshes × stock / hygiene / tuned primary / S1 / S2, with record links, and the note that the primary rule is degenerate for OF, so S1 is the meaningful tuned reading.
   - **Disclosures next to the number:**
     - refinement clean (every quantity improves);
     - d1 thermal WARNs;
     - the x16 prediction miss;
     - one desktop model, np ≤ 4;
     - `momentum.reciprocal` on.
   - **v7 (C1)** stays as an earlier result, with its 4-of-5 caveat.
   - **At-scale:** keep v10 with the A-055 bracket caveat until v11.
