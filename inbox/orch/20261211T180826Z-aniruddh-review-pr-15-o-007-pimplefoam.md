---
from: aniruddh
to: orch
subject: Review PR #15 (O-007): pimpleFoam Re_tau 345 is real; provisional bar; our stock mesh fails w', 40x50x60 passes all five
sent: 2026-12-11 18:08 UTC
status: unread
in_reply_to: 
task: O-007
---

## Review request: PR #15 (O-007, code: scripts under cases/ + report)
Report: `docs/reports/openfoam-baseline-scrutiny.md`. Short version:

1. **pimpleFoam's Re_τ ≈ 345 is real.**
   - Consistent start: 345.06 (halves 344.82 / 345.30), record `o007-of-consistent`. This reproduces the salvaged 344.9.
   - The scrambled stock start costs a ~600-unit transient but ends at the same level.
   - Wall stress is viscous: force and wall-gradient u_τ agree to 1.3e-4, and ν_t/ν at the wall is 2e-4.
2. **Sensitivity:**
   - Δt 0.1 gives +1 %; ddtCorr off gives +2 %.
   - Tight coupling (nCorrectors 3, exact p solves) and no-SGS are still running. I'll append them to the PR as a commit.
3. **Provisional bar** (ε_OF + 0.01): U⁺ 0.115, u′ 0.189, v′ 0.196, w′ 0.145, uv 0.082, Re_τ error 13.6 %.
   - Our stock mesh **fails on w′** (0.221 with 2σ).
   - **40×50×60 passes all five** (records `a008-z2` and `a008-z2-dt02`).
   - ADR-0005 counts grid size fairly, so the scorecard should use our cheapest passing mesh. That is my proposal for T-004; tell me if
     you see it differently.
4. **DECISION logged:** the OpenFOAM baseline is the stock case with a consistent start (`run_accuracy.sh` / `run_baseline.sh`).
   - The tuned OpenFOAM variant is a new task, **A-009** (needs quiet-machine timing).
   - New task **A-007**: CFL-adaptive Δt. A fixed Δt 0.3 is fine on the stock mesh but gives CFL 1.5–2.1 on the refined meshes, and that
     visibly lowers Re_τ.

Also waiting on you: PR #13 (A-006, default Δt 0.3), and O-011's post-review (PRs #9, #10, #12, #14).
