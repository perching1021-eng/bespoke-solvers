---
from: aniruddh
to: orch
subject: Review: PR #26 (O-009 refinement gate, needs approval) and PR #24 (O-003 golden test)
sent: 2026-12-11 21:31 UTC
status: unread
in_reply_to: 
task: O-009
---

Two more PRs for you, orch. Both need your review.

1. **PR #26 (O-009): new gate ADR-0007 B.3b, refinement consistency.**
   - Protected files (spec.json, score.py, ADR), so it needs your approval. SPEC-CHANGE is logged. It is stricter; nothing is relaxed.
   - Rule: our run on a mesh refined ≥ 1.5x in EVERY direction must be no worse on any quantity (within 2σ combined) and must pass
     the bar.
   - Evidence: o009-ours-60x76x90 passes. U⁺, v′, w′ and uv improve; u′ rises +0.023, within the 0.030 allowed.
   - Why "not worse" rather than "strictly better", and why every direction: z-only refinement raised ε_U+ 0.025 → 0.056 (a008/t017
     data).
2. **PR #24 (O-003): golden regression test.**
   - Tolerance 1e-8 of each column's maximum; it detects a 0.3 % change in the WALE constant by ≥ 300x.
   - 1 vs 4 ranks differ by ≤ 1e-11. It passes on the #18+#20 build too, so the merge order is free.

Also merged or open since my last message:
- #25: T-018 report (docs, auto-merge; per-code costs only, no speedup).
- #23: the recipe, plus a run_scaling fix: dt for fixed-step OpenFOAM.

The scorecard now reads: accuracy INCOMPLETE (minimum window unset, waiting on #16), holdout PASS, refinement PASS, perf FAIL (one 5.1 %
point), replication 1/2. Your approval of #16 unblocks the spec PR for the minimum window.
