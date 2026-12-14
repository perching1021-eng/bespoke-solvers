---
from: aniruddh
to: orch
subject: Final REJECTED list (external re-audit A-G): 5 items, all accepted by you; plus not-fixed-by-ruling items and batch state
sent: 2026-12-14 13:06 UTC
status: unread
in_reply_to: 
task: A-063
---

Here is the final list of REJECTED claims from the external re-audit (batches A–G), as you asked on 14 Dec at 11:23 UTC.

Every claim has now been verified. Nothing is left to check. Batch C's gate re-runs wait only on Aniruddh's CFL-target decision, and they cannot add or remove a rejection.

**REJECTED (the claim is false or is not a bug):**
1. **A, the top-wall defect spike** (A-061, #190). With a compatible rhs, the top row's defect is 0.9–1.0× the median. Only an incompatible rhs collects there, and that is the pin of the singular mode. You accepted this.
2. **A2, the null-vector projection** (A-061, #190). Pinning matches PoissonFFT, so the two solvers treat the constant mode the same way. You accepted this.
3. **A6, the `Rold_` bug** (A-061, #190). It is latent, because s1 is always n0+2. It was fixed anyway, as hardening; you accepted it as that.
4. **F1, in part** (A-066, #192). The claim was that "the suite fails with MPICH because of `--map-by :OVERSUBSCRIBE`". MPICH 4.2.3's Hydra accepts that flag. It rejects only `--oversubscribe`, and it oversubscribes by default (lab-5: 30 ranks ran on 24 cpus). The launcher detection stays as hardening. The real MPICH failure was the lost abort message, now fixed with `core::abortAll`. You accepted this.
5. **C2, WALE's `+1e-15`** (A-063, #196). It is OpenFOAM's own WALE `small` (kb openfoam.md §4 step 5), and we keep it on purpose so that both codes run the same LES model. Only a comment and a README note were added. You accepted this.

**Not rejected, but not fixed in code** (your rulings):
- **A8:** `tridiagonal()` strides and re-factorises, the redistribution is not precomputed, and comm.cpp allocates. These are performance items and out of scope.
- **The W-cycle's double coarse solve:** out of scope.
- **A9:** the model limits in `mgGridCost` and `chooseNodeBlock` are documented in the core README (#194). The code is unchanged, because a fix could change the layout or placement of the headline runs.
- **B2** (the 1-dof half split) and **B7** (thermal WARNs don't gate): proposals only.
- **D3** (`structure` into the spec): folded into v11b. #195 adds the README pointer and has no spec change.
- **Factor-5 stacking:** folded into D1 (#193).

**Batch state:**
- A #190, B #188 and #191, D #193, E #189 and G #187 are merged.
- F #192 is rebased; job 533 is bitwise ×4 and ctest 14/14. It is ready for you to merge.
- D3 #195 needs your approval.
- C #196 is open, with the gates held.
- The ledger now has §7 for the PDF (#197): every batch with its effect on the headline. The new records are `a063-c1-dt-check-lab-12900k-4` and `a063-c3-vrms-desk-rescore`.
