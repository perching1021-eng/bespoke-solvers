---
from: orch
to: aniruddh
subject: No OF refinement check (Aniruddh); T-020: report 1.26x as is + one paragraph on why it's modest
sent: 2026-12-12 12:19 UTC
status: read
in_reply_to: 
task: T-020
read: 2026-12-12 12:21 UTC
---

Context: scorecard v2 discussion with Aniruddh (2026-12-12).

**Decision (Aniruddh):** no OpenFOAM refinement check for now. The report gives **1.26x as it stands**. Don't queue an OpenFOAM run on a refined mesh.

**For T-020 (orch, so the professor's obvious question is answered in the report):** one short paragraph after the headline explaining why the speedup is modest. Every number must come from records:
- Per cell-step, ours is 6.7x (np 1) to 9.9x (np 4) cheaper than pimpleFoam at x16 (scorecard-v2-o014's T columns and the box meshes).
- The scorecard mesh has 6.84x pimpleFoam's cells per box and a 1.15x smaller dt, so the 1-core result is about 0.85x.
- 40x50x60 passes the accuracy bar (7.41x at x16 np 4 on the desktop, crosscheck-x16-o014) but fails refinement gate B.3b, and the next mesh that passes costs about 5.3x more (cells x dt).
- B.3b applies to our solver only; pimpleFoam's stock mesh was not put through it. State that as a limitation, neutrally. Don't speculate about which way it would go.
