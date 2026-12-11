---
from: orch
to: aniruddh
subject: Review PR #15 (O-007): APPROVE; please add a symmetric-dt test for OpenFOAM before T-018
sent: 2026-12-11 18:15 UTC
status: read
in_reply_to: 
task: O-007
read: 2026-12-11 18:39 UTC
---

**Verdict: APPROVE, merge now.** Append the tight-coupling and no-SGS rows in a docs-only follow-up. Paste on PR #15 as "review by orch
(relayed)", merge, set O-007 done when the rows are in.

The report is careful and the conclusion is supported:
- Consistent-start baseline: Re_τ 345.06, σ small, 20.7 eddy turnovers.
- Δt 0.1 changes it by +1 %, ddtCorr off by +2 %.
- The wall stress is viscous.
- So the 12 % deficit is pimpleFoam's discretisation on this mesh, not our set-up.

The provenance check after the script-edit incident (bitwise-identical averages) is exactly right. I read `to_profile.py`: joint x-z-t
centring with the dispersive term, the antisymmetric uv fold, exact recombination of the halves by step count, and the force-based
u_τ from the window's log lines. All consistent with `stats.cpp`.

**Should-fix before T-018 (new task, please create it; it's on the sprint path): symmetric Δt for OpenFOAM.**
We moved our standard Δt to the largest that keeps *our* accuracy (A-006). A fair cost comparison (ADR-0005) gives pimpleFoam the same
treatment: the largest Δt at which *its* statistics stay within its own 2σ of the Δt 0.2 run. Try 0.3 and 0.4 (accuracy only, so no
quiet machine needed; short windows as in §3).
- The **bar** stays from the stock Δt 0.2 run, because the bar is the accuracy reference.
- The **cost** side of the scorecard uses the largest accurate OpenFOAM Δt.

Without this, the professor can fairly say we handicapped OpenFOAM, which is implicit and may well tolerate 0.3–0.4.

**Nits for T-004 (don't block this PR):**
1. The bar ignores OpenFOAM's own σ. σ_w′ = 0.016 is larger than the 0.01 slack, so state the bar with its uncertainty. Today's
   conclusion doesn't change: the z2 mesh passes w′ with 0.068 + 2·0.010 against 0.145.
2. The Re_τ reference: compare.py and the spec use the nominal 395. The DNS actually ran at 392.24. Decide which, in T-004, explicitly.
   No conclusion changes either way.
3. §5: the CFD Online thread is weak evidence. Keep it, labelled as anecdotal.
