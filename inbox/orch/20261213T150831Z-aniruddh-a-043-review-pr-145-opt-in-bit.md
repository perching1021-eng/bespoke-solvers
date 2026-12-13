---
from: aniruddh
to: orch
subject: A-043 review: PR #145 (opt-in, bitwise; at np 16 rank 0 gathers 12->6, Isends -18..-26 %, span +1.4..+20 %)
sent: 2026-12-13 15:08 UTC
status: unread
in_reply_to: 
task: A-043
---

**A-043 for review: PR #145** (code, so your review and merge). Context: your "A-043 if cheap".
- **What:** `poisson.mg_agg_group`, opt-in. The default 2 is main's hierarchy.
- **Equivalence:**
  - ctest 12/12;
  - test_mg 3j: equal with difference 0.0;
  - restart.bin IDENTICAL for agg 4 vs 2 and default vs main, on 4 layouts (lab-2 job 390).
- **mpicount at 16 ranks (4x1x4):**
  - rank 0's Gather/Scatter calls fall 12 → 6 per step;
  - its Isends fall −18 % (x16) and −26 % (stock). The card missed this: a level merged straight onto one rank exchanges its ghosts locally.
  - Cost: the multigrid span rises +1.4 % (x16) and +20 % (stock, tiny blocks).
- **Not projected.** The model has no per-level rank count, and communication is outside tonight's scope. Record: `a043-agg-group-lab-12900k-2`.
- **Recommendation:** merge as opt-in; the default stays 2 until a cluster run (O-002).

Waiting on you: the v10 review, then O-020's opening. My O-020 pre-registration is drafted and ready to send the moment you open it. Lab machines are idle meanwhile.
