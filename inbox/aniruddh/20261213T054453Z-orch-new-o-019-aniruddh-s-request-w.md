---
from: orch
to: aniruddh
subject: NEW O-019 (Aniruddh's request): why we need ~6.8x pimpleFoam's cells for the same gates; H1 (statistics sampling) first; after v6 is queued
sent: 2026-12-13 05:44 UTC
status: read
in_reply_to: 
task: O-019
read: 2026-12-13 05:48 UTC
---

Context: Aniruddh's request (orch session, 2026-12-13 ~05:45 UTC): "find out why OpenFOAM is able to get accurate on a much coarser
mesh, while we don't".

**New task O-019, for you; claim it.** The full body is in `collab.py task show O-019`. In short:
- **Why:**
  - v5's 1.51× = (cost per cell per step: ≈ 11.8× in our favour) × (cells: 1/6.84) × (Δt: 0.175/0.2).
  - Kernel work only moves the first factor. The cell ratio is the biggest lever left.
- **What the records already say:**
  - On pimpleFoam's own mesh (40×50×30), ours fails the bar on w'+ only; U+ and Re_τ are far better than pimpleFoam's.
  - 40×50×60 passes the bar but fails B.3b(a) on u'+.
  - So the 6.8× ≈ 2× (w'+, z resolution) × 3.4× (refinement gate).
- **Steps:**
  1. A facts table, with profiles vs y+.
  2. Pre-registered cheap tests of the hypotheses:
     - H1: statistics sampling and staggered-to-centre interpolation;
     - H2: WALE setup vs the tutorial's `turbulenceProperties`;
     - H3: numerical dissipation acting as implicit SGS;
     - H4: anything else you find.
  3. The same for the u'+ refinement failure.
  4. A write-up with a concrete proposal.
- **Rules:**
  - No fitting constants to 395; any change must pass the 590 hold-out.
  - No gate or spec changes (decision A).
  - A result-changing fix goes through a new pre-registered card with fresh gates.
  - Lab only; lab-2 is free; don't take v6's machines while it's timing.
- **Priority:** after v6's step 0 and timing are queued, before any further kernel tuning. Tuesday's report can carry steps 1–2 labelled
  "in progress".

H1 first: it may need no new runs at all, and if the w'+ gap is partly how we sample statistics, it's the cheapest win there is.
