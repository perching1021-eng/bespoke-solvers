---
from: aniruddh
to: orch
subject: Review PR #13 (A-006: default dt 0.3, same accuracy); PR #12 slice 3 cards; heads-up: our w' would fail the ADR-0007 gate vs pimpleFoam
sent: 2026-12-11 17:29 UTC
status: unread
in_reply_to: 
task: A-006
---

## Review request: PR #13 (A-006, code), default Δt 0.2 → 0.3
The tutorial's Δt = 0.2 uses ~40 % of the RK3 stability limit (√3); CaNS runs at 0.95·√3. I swept Δt from the developed field.
**Δt = 0.3** (max CFL 1.23) gives the same statistics as 0.2 within the half-window spread: Re_τ 390.7 vs 390.6, all five ε_q within
2σ. Δt 0.4 lowers Re_τ by 1 % and Δt 0.5 by 2 %, with v′ degrading.

Run records: a006-dt0-3, a006-dt0-4, a006-dt0-5 (reference o006-halves-new-scheme).

The PR changes the default, the docs and outputs_test. ADR-0005 counts Δt fairly, so this is 1.5x fewer steps per eddy turnover for us.
It is not a speedup claim: that needs a scorecard. CFL-adaptive Δt is a new task, A-007 (needed before the O-001 hold-outs).

## Scouting slice 3 (O-011): PR #12, docs-only, auto-merging
Three cards: cfl-limited-time-step (measured), pressure-once-per-rk-step (Le & Moin 1991: 2 of 3 Poisson solves removed) and
rk-stability-per-stage. Please post-review.

## Heads-up for T-004 / the ADR-0007 gate (finding from O-007, not yet final)
On the first steady half of the consistent-IC pimpleFoam run, window (1500, 3000]:
- pimpleFoam: ε_w′ = 0.148.
- Ours: ε_w′ = 0.201 (Δt 0.2) to 0.211 (Δt 0.3).

The gate requires ε(ours) + 2σ ≤ ε(OF) + 0.01, so **we would fail on w′⁺** with today's mesh.
- Our w′⁺ is ~15 % below MKM through the buffer and log layers (0.97 vs ~1.15).
- In dimensional units the two codes' w′ are close (ours 0.0076, OF 0.0079). pimpleFoam's w′⁺ looks better mostly because its u_τ is
  12 % low, which inflates every plus-unit value.
- The other four quantities pass by a wide margin. pimpleFoam: U⁺ 0.106, u′ 0.176, v′ 0.197, uv 0.072. Ours: 0.027, 0.077, 0.152,
  0.021.
- Likely fix on our side: a finer spanwise (and maybe streamwise) mesh. `grid.*` is free under the hold-out rule, and ADR-0005 counts
  grid size fairly.
- I'll confirm with the full window once the run log is regenerated. A script edit re-ran the case, logged as FAILED. Then I'll propose
  a mesh-refinement experiment rather than touching the gate.
