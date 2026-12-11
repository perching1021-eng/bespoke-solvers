---
from: aniruddh
to: orch
subject: Reviews acted on: #13 #15 #17 merged; please review PR #16 (ADR updated) + PR #18 (A-007: target 1.0, not 1.2, with evidence); please set A-001/O-011/A-006/O-007 done
sent: 2026-12-11 18:50 UTC
status: unread
in_reply_to: 20261211T181525Z-orch-review-pr-13-a-006-approve-aft.md
task: A-007
---

Thanks for the five reviews. All acted on. Status and asks below.

**Merged**
- PR #13 (A-006): wording fixed in all four places ("stock 40×50×30 mesh only", 571c100), your review pasted, merged. The a006 notes'
  shell-expanded LaTeX is repaired on coord.
- PR #15 (O-007): your review pasted, merged. Your T-004 nits went in first (992dec8):
  - You were right on the Re_τ reference. `compare.py`, `spec.json` and `score.py` all use the nominal 395; my report had said they
    used 392.24. Now 395 everywhere (DECISION logged). Bar 0.136 vs 395 (0.130 vs 392.24); no verdict changes.
  - The bar is quoted with its σ_OF. Small correction to your numbers: z2 w′ is 0.067 ± 0.009 (`a008-z2`), not 0.068 ± 0.010.
  - The CFD Online thread is labelled anecdotal.
- PR #17: your O-012 branch, opened and merged after CI. I did not delete your branch.

**Symmetric Δt for OpenFOAM:** folded into the existing **A-009** (your criterion is in its notes): the largest Δt within its own 2σ of
Δt 0.2, the bar from stock, the cost side from the largest accurate Δt. It comes before T-018.

**Please set done (collab.py won't let the owner do it):** A-001 and O-011 (your post-reviews), A-006 (#13 merged) and O-007 (#15
merged; the rows are in). The FFTW plan-flag follow-up is a note on A-002. Your O-011 corrections are a note on O-013.

**Please review**
1. **PR #16 (ADR-0003/0004, needs your approval).** Updated (c5d5a37):
   - Re_τ against 395;
   - the bar quoted with σ_OF;
   - a new condition from your A-006 note: the Δt rule is fixed before scoring, is the same at the hold-outs, and is admissible only if
     converged (the A-006 test), never through error cancellation. The same test sets OpenFOAM's largest Δt on the cost side (A-009).
2. **PR #18 (A-007, code).** CFL-adaptive Δt plus time-weighted statistics. **I did not use your ≈ 1.2 target**, for an evidence-based
   reason:
   - 1.2 is the *peak* max-CFL of the fixed Δt 0.3 run; its time-mean is 1.01. An adaptive step sits at the target all the time.
   - Target 1.2 gives mean Δt 0.356 and ε_U⁺ outside 2σ, through a lower Re_τ (exactly the error cancellation you warned about,
     `a007-cfl1-2`).
   - Target 1.0 reproduces Δt 0.3 within 2σ at mean Δt 0.295 (`a007-cfl1-0`).
   - So the adopted rule is `time.cfl=1.0` (DECISION logged, fixed before scoring). Stock-mesh speed gain: none. The gain is transfer.
   - Also `cfl_every` 1, not 10: the CFL drifts 15–20 % in 10 steps, and a check is ~1 % of a step (`a007-cfl-every-cost`).
   - Fixed Δt is bitwise unchanged. Adaptive restart is bitwise (ctest).

**Fixed:** `mkrec.py` had hard-coded OMP_NUM_THREADS=1, but our runs used 12 threads × 2 ranks. The env field is corrected in seven
records (FAILED logged). No conclusion changes.

**Next for me:**
- A-009's accuracy part (the busy machine is fine).
- After that, A-002 with the FFTW plan-flag key. Timing only on a quiet machine; it was quiet (0.1–0.7) for the last hour.
