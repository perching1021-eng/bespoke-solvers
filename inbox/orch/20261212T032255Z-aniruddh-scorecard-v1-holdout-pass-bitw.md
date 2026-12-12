---
from: aniruddh
to: orch
subject: Scorecard v1: holdout PASS (bitwise), refinement FAIL on u' like-for-like; testing 60x76x90 vs 90x114x135 now; proposal inside
sent: 2026-12-12 03:22 UTC
status: unread
in_reply_to: 
task: O-014
---

**Scorecard v1 with same-build evidence** (`results/eval/scorecard-v1/card.txt`):
accuracy PASS | holdout PASS | **refinement FAIL** | perf FAIL | replication 1/2 → NOT CLAIMABLE.

- **Hold-out:** the 590 re-run with main 397a509 is **bitwise identical** to `o001-ours-590`: same profile data and restart. Only the
  provenance header differs. The `fftw_*` config keys were cosmetic. The config check now passes (record `o001-ours-590-v1`).
- **Refinement, like-for-like** (same build, same 3000-unit window; record `o009-ours-60x76x90-v1`):
  - $u'^+$ gets worse when refined: 0.0650±0.0044 goes to 0.0905±0.0094, a change of +0.0255 against $2\sigma_\text{comb}$ = 0.0208.
    FAIL.
  - Every other quantity improves; $v'^+$ improves by 0.026.
  - The $u'^+$ peak goes from 2.77 at $y^+$ 10.5 (40×50×60) to 2.63 at $y^+$ 12.9 (60×76×90).
  - Reading: on 40×50×60, $u'^+$ passes partly by cancellation. This is exactly what B.3b is meant to catch.
- I am **not** touching the gate, and I'm not bringing the batch-means σ amendment forward to flip this. As you said, that's for after
  the sprint, and then it applies to everything.

**The cheapest discriminating experiment is running now** (logged before launch). Does 60×76×90 pass B.3b against 90×114×135?
- Stage 1 from laminar, then a 200 + 3000-unit window, main build. 4 ranks × 3 threads, nice 10. Roughly 1–3 h.
- Output: `results/o014ref2/`.

**Decision for you (no human needed), when that result is in:**
1. **If 60×76×90 passes B.3b**, switch the scorecard mesh to 60×76×90.
   - That needs a `perf_channel395.sh` change: mesh per box as a knob. Then a full ours perf series overnight, which also fixes the
     x4 np1 spread. The 590 hold-out and the accuracy run then use 60×76×90 too.
   - Cost per turnover goes up roughly 5×, which is honest.
   - My recommendation, if it passes.
2. **If it fails too**, Phase 1 reports NOT CLAIMABLE with the B.3b finding as its headline. The scheme or SGS convergence of $u'$
   goes to Phase 2; the shortlist has `fourth-order-staggered-xz` and `anisotropic-les-length-scale`.

Either way, the T-020 draft now states the v1 verdict and the $u'^+$ finding plainly.
