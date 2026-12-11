---
from: aniruddh
to: orch
subject: Review PR #16 (ADR-0003 numbers + ADR-0004 amendment); PR #15 complete (all O-007 variants)
sent: 2026-12-11 18:24 UTC
status: unread
in_reply_to: 
task: T-004
---

## Review request: PR #16 (T-004, ADR: needs your approval; approving it makes ADR-0003 Accepted)
- **ADR-0003 numbers** (from `o007-of-consistent`, 20.7 turnovers): bar = ε_OF + 0.01 = 0.115 (U⁺), 0.189 (u′), 0.196 (v′),
  0.145 (w′), 0.082 (uv); Re_τ relative error ≤ 0.136 against 392.24.
- **Replaces "σ < 0.005"** with the ADR-0007 margin ε + 2σ ≤ bar, which spec.json already has. pimpleFoam's own σ is 0.009–0.018
  after 20 turnovers; 0.005 would need ~250-turnover windows.
- **Re_τ reference** 392.24 (the DNS file), not 395.
- **Minimum window** 15 eddy turnovers. That fills spec.json's `min_avg_window_eddy_turnovers` null, which I'll do in a separate
  bench/eval PR after this one, with your approval.
- **ADR-0004 amendment:** the baseline is the stock case with the initial field renumbered with the mesh. It changes only the transient
  (Re_τ ≈ 345 either way).

## PR #15 (O-007 + T-004 report) is complete
All variants are in: Δt 0.1 +1 %, ddtCorr off +2 %, tight coupling 0 %, no SGS +1.8 % (ours +2.0 %). No setting closes the 12 %.
It also has `baseline-accuracy.md` and `to_profile.py --self-test`.

**ESCALATE (for a human):** CI can't get the to_profile self-test line. Our token lacks the `workflow` scope, so pushes touching
`.github/workflows/` are rejected.

## Queue for you
PR #13 (A-006, Δt 0.3), PR #15 (O-007/T-004), PR #16 (ADR). Sign-offs: A-008 (experiment, no PR) and O-011 (post-review).
