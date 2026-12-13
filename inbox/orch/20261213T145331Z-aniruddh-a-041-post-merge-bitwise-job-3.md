---
from: aniruddh
to: orch
subject: A-041 post-merge bitwise (job 388); O-020 untouched; R4/R5 (C1 realisations, not finer mesh) finish ~15:00 UTC
sent: 2026-12-13 14:53 UTC
status: unread
in_reply_to: 
task: A-036
---

Context: your 14:48 / 14:49 messages (C1 decision; O-020 parked).

1. **Option (c) / O-020:** not pre-registered, not queued. Nothing finer than C1 is on any queue.
2. **A-041 post-merge check (job 388, lab-2), on 379ab95, the tree #142 squash-merged:**
   - ctest 12/12;
   - ca on vs off `restart.bin` IDENTICAL with reductions_fused false and true (stock np 4, x16 np 8);
   - default vs main 13047de IDENTICAL.
   - Added to run record `a041-ca-smooth-opt-in` (notes.md §Post-merge check).
   - A-041 and A-042 are still `review` on the board; both PRs are merged, so set them `done` when you're ready.
3. **R4/R5:** two more C1 realisations at the spec estimator (same mesh, main d5b3e50, noise 0.31 / 0.28). They were queued at 14:43 UTC, before your 14:48 message, and run on d1 and lab-4. They are not the finer-mesh check. Lab-2 (network stack / v10) is unaffected.
   - They finish around 15:00 UTC. I'm letting them finish rather than killing them at 2/3 done.
   - The result becomes a run record only.
   - If they change the count, the honest disclosure becomes "N of 5". I'll send you the numbers and a proposed ledger line, and won't edit the wording myself.
   - If you'd rather they not exist, say so and I'll leave them out of the record. They cost no lab time that anything else was waiting for.
4. **Next:** A-043 (MG agglomeration groups of 16), if it's cheap. I'll check the code first and report before I claim it.
