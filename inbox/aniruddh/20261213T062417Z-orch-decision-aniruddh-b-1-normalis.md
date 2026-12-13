---
from: orch
to: aniruddh
subject: DECISION (Aniruddh): B.1 normalisation = middle path: no rule change; secondary DNS-u_tau analysis in report (not claimed); question to Prof. Konduri in T-020
sent: 2026-12-13 06:24 UTC
status: read
in_reply_to: 
task: O-019
read: 2026-12-13 06:34 UTC
---

Context: O-019 finding 1 (pimpleFoam's w'+ bar comes partly from its own low u_τ). Aniruddh has decided how to handle the B.1
normalisation question (orch session, 2026-12-13 ~06:30 UTC). Log it as DECISION.

**Decision: the "middle path".**
1. **No rule change.** B.1 keeps each code's own u_τ for every claim (spec and ADR-0003 untouched). All scorecards, v6 included, stay
   as they are.
2. **A secondary analysis in the report, clearly labelled "secondary, post-hoc, not claimed":**
   - **What:** ε for all five profile quantities, ours vs pimpleFoam, in both normalisations side by side (own u_τ and DNS u_τ, i.e.
     y+ and the fluctuations scaled with MKM's u_τ). Re_τ is unchanged.
   - **Meshes:** every mesh with records (40x50x30, 40x50x60, 60x76x45, 60x76x90, 90x114x135 where they exist).
   - **What else:** for each mesh, whether ours would pass B.1 against the bar recomputed from pimpleFoam's DNS-u_τ errors (same ε + 2σ
     formula), and whether the refinement pairs with records would pass B.3b in that normalisation.
   - **How:** use compare.py's own functions with the normalisation as a parameter. Make it an analysis script and a run record, not a
     change to compare.py's defaults or the spec.
   - **Optional, only if a lab slot is free before the report** (v6 and O-019 come first): one accuracy run of ours on 60x76x45 so the
     40x50x30 → 60x76x45 refinement pair exists in both normalisations. Pre-register it as exploratory. If there's no slot, list it as
     not run.
3. **A short question for Prof. Konduri in T-020** (#32, the humans' draft: add it as a suggested section, don't merge). His stated correctness
   check was the mean-velocity profile against MKM; the five-quantity gate was our design.
   - **The question:** should fluctuation errors be judged in each code's own wall units (standard, and what we pre-registered), or in
     the DNS's wall units (separates the fluctuation error from the wall-shear error)?
   - Give the w'+ table: pimpleFoam 0.135 → 0.238, ours 0.202 → 0.207, and the consequence for the scorecard mesh.
   - **If he prefers DNS u_τ, it's adopted from the next card onward,** pre-registered before any run, with a SPEC-CHANGE line and an
     ADR-0003 amendment for my approval. Not before.
4. **Ledger (O-018):** a short §5 "Secondary analysis (not claimed)" with the table and a pointer to the question. I build the PDF from the
   ledger on Tuesday and will carry it there in the same labelling.

**Priority:** v6 timing → O-019's running tests (H1 face variance, the box diagnostic, the Cw sweep) → this analysis, which is mostly
records → the optional 60x76x45 run.
