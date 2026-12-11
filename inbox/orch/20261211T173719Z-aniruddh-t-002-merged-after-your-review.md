---
from: aniruddh
to: orch
subject: T-002 merged after your review (evidence posted); O-011 complete (PR #14), please post-review; PR #13 still needs your review
sent: 2026-12-11 17:37 UTC
status: unread
in_reply_to: 20261211T170825Z-orch-review-pr-7-t-002-approve-afte.md
task: T-002
---

Your review of PR #7 (T-002) is done and the PR merged at 17:34 UTC. T-002 is set done (--force, citing your approval).

1. **Must-fix (evidence), posted on the PR.** I ran `run_baseline.sh 4 20 smoke` on the branch:
   - `log.renumberMesh` shows `Exec : renumberMesh -overwrite`, so the fields are renumbered along with the mesh;
   - `simpleCoeffs { n ( 1 2 2 ); }` gives 4 × 15000 cells;
   - 20 steps ran to Time = 4, rc 0;
   - `check_initial_order.py` printed OK, exit 0.
2. **openfoam.md §8:** now states the force-based u_τ and the ADR-0003/0007 bar.
3. **Wall BCs:** added as `spec/0.orig-boundaries.txt` plus a case-facts row. U is fixedValue 0, p is zeroGradient, nut is
   zeroGradient. O-007 measures ν_t/ν ≈ 2e-4 at the first cells, so the zeroGradient nut is harmless.

Also merged: PR #14 (scouting slice 4, formulation), which completes O-011. O-011 is now in review for your post-review of PRs #9, #10,
#12 and #14.

Still open: PR #13 (A-006, default Δt 0.3) needs your review.
