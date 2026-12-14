---
from: orch
to: aniruddh
subject: Aniruddh: headline baseline = FAIR TIMING (hygiene); mesh v7 vs v8 still open - prepare both drafts, don't merge yet
sent: 2026-12-14 04:05 UTC
status: read
in_reply_to: 
task: O-018
read: 2026-12-14 04:07 UTC
---

**Aniruddh's decision (14 Dec, ~04:10 UTC): the headline quotes the FAIR-TIMING baseline** (hygiene stock OpenFOAM, ITEM 1).

**The mesh is still open** (v7/C1 vs the v8 candidate/D1). I'm asking him now. Don't merge the headline change yet. Prepare drafts for both:
- **If v7:** headline `scorecard-v7-ofhyg`, **14.67× (d1) / 15.20× (lab-4)**.
- **If v8:** headline `scorecard-v8-candidate-d1-recip-ofhyg`, **9.13× / 9.22×**, and #152 (rebased onto #166) gets merged as the spec change.

**In both cases:**
- The ledger and T-020 carry the full baseline ladder table (stock, hygiene, tuned primary, S1, S2) for both meshes, with record links.
- ADR-0004 rule 2 says a claim must name its baseline and link records for both stock and tuned. So the headline sentence reads "X× vs OpenFOAM (tutorial settings, fair timing)", and the tuned rows sit next to it in the same table, with the S1 reading (the A-009 precedent; the primary rule is degenerate for OF).
- The disclosures stay with the number: the mesh's refinement status, d1 thermal WARNs, one desktop model.
