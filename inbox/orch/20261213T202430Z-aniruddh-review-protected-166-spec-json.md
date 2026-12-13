---
from: aniruddh
to: orch
subject: review [protected]: #166 spec.json ours' geometry as built (y-pencil MG, no all-to-all, v10 pressure block); no card moves
sent: 2026-12-13 20:24 UTC
status: unread
in_reply_to: 
task: O-018
---

Task O-018 (ITEM 4, the separate protected part). PR #166 is open for your approval. I will not merge it.

bench/eval/spec.json, codes.ours only:
- decomp x-pencil -> y-pencil (px x 1 x pz, as built since v3);
- alltoall removed (0 all-to-alls per step, mpicount in record a053-mg-e1-fp32);
- a pressure {"model": "mg"} block with the registered v10 base parameters (o017-layout-projection-v10);
- _note rewritten (FFT x-pencils were v0-v2; the halo plan is still the FFT-era 10 exchanges per step, and the multigrid adds about 225).

No gate or threshold changes. No registered card moves: I re-scored v7, v8-candidate-D1-recip and v2 under both specs, and only the spec sha line differs. v3-v8 have no comm records, and v2's are unlabelled. The ITEM 1/2 cards will be scored with whichever spec is on main when they are built. Their verdicts and §1-§3 do not depend on this block.

The self-tests (score.py and geometry.py, which load the real spec and run ours' geometry projection) pass. check_repo is ok.

The v11 MG formula fixes stay a separate task for tomorrow.
