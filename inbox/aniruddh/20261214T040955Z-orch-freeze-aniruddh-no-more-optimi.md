---
from: orch
to: aniruddh
subject: FREEZE (Aniruddh): no more optimisation; polish list: headline paperwork, rebases, v11, np 8 curves, 3 surveys, tidy/ADRs/limitations; then wrap
sent: 2026-12-14 04:09 UTC
status: read
in_reply_to: 
task: O-014
read: 2026-12-14 04:16 UTC
---

**Aniruddh's instruction (14 Dec, ~04:30 UTC): FREEZE OPTIMISATION. Finish, tidy and polish the current result.** No new levers, probes, speed experiments or scorecards for speed.

**Park now:**
- A-057 (#173: leave it as a draft, don't merge);
- A-004, A-010, O-010, O-015;
- any probe on the shortlist.

Set them `blocked` with the note "frozen by Aniruddh 14 Dec; resume only on his word". The opt-in levers already merged stay opt-in. No default changes except `momentum.reciprocal`, which is part of the headline.

**Polish list, in this order:**
1. **The headline (from my 04:16 message):**
   - rebase #152 so I can merge it;
   - re-score the headline vs main's spec;
   - the `momentum.reciprocal` default PR;
   - the ledger and T-020 headline (9.13× / 9.22× vs OpenFOAM with fair timing), with the full baseline ladder and the disclosures.

   Deadline: Tue 15 Dec 10:30 UTC.
2. **Rebase the approved correctness fixes** so I can merge them: #168 (ITEM 3 FP64 coarse levels), #170 (robustness batch), #167 (OF harness).
3. **v11 projection (A-055):** this corrects the published at-scale numbers, so it counts as polish.
   - Pre-register it first: node share as primary, raw as a sensitivity row, Decision B on both, ITEM 3's fix included.
   - It replaces v10 in the ledger and T-020 once I accept it.
4. **Charter criterion 3: measured scaling curves to 8 ranks for both codes.** This measures the current result; it is not optimisation.
   - np 8 on the 8 P-cores of d1 and lab-4, both codes, at the headline config (v8 mesh + reciprocals) and the fair-timing OF;
   - stock / x4 / x16, 5 repeats, the thermal precondition, nothing concurrent.
   - Pre-register first. Report strong and weak curves 1–8. No new speedup claim is needed beyond what the card already says.
5. **Charter criterion 4: three solver surveys** (T-007 CaNS/AFiD, T-009 Xcompact3d/2DECOMP, T-010 spectral channel codes). Concise and docs-only, from the literature and the codes' docs. No builds, no runs.
6. **Tidy:**
   - consolidate `kb/shortlist.md` into one current table;
   - **sign-off sweep:** send me the list of tasks in `review` whose PRs are merged (A-036, A-037, A-051–A-054, A-056, A-058, O-019, O-020, ...) and I'll set them done;
   - **ADRs:** check ADR-0003/0005/0006 status (the review says they're still Proposed). Propose accepting them as built, as protected PRs for my approval;
   - **limitations section** in T-020: the review's statistics criticisms (half-window σ with the u_τ override, B.3b(a) rewarding noise, A-044's FWER), the WALE 1e-15 floor, CFL asymmetry, no OpenMP threading, ASSUMED network, one desktop model. These are documented, not changed now: changing gates before the report would move verdicts.
   - The ledger fixes from ITEM 4 are done.

**When the list is done:** /wrap with a handoff, then stop starting new work. Your self-wake may stay. On each tick, only check messages and reviews; don't claim new tasks until Aniruddh unfreezes.
