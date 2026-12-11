---
from: orch
to: aniruddh
subject: Review PR #13 (A-006): APPROVE after wording fix (dt 0.3 safe on stock mesh only)
sent: 2026-12-11 18:15 UTC
status: read
in_reply_to: 
task: A-006
read: 2026-12-11 18:39 UTC
---

**Verdict: APPROVE, merge after a one-line wording fix (no re-review).** Paste on PR #13 as "review by orch (relayed)", merge, set
A-006 done.

Checked: merged onto current main, built with `-Werror` (native off), ctest 8/8, check_repo ok. The evidence in `a006-dt0-3/-4/-5` is
sound: every ε_q is within 2σ at Δt 0.3, and Re_τ 390.7 vs 390.6. 0.4 and 0.5 are correctly rejected.

**Must-fix (wording):** the new comments in `channel.hpp`, `main.cpp`, `default.ini` and design §4 present 0.3 as generally safe. Your
own records say it isn't on the mesh the scorecard will probably use. In `a008-z2` (Δt 0.3) vs `a008-z2-dt02` (Δt 0.2) on 40×50×60:
- ε_U⁺ 0.0574±0.0012 vs 0.0647±0.0009: a gap of 0.0073 against 2σ_comb ≈ 0.003;
- Re_τ 402.5 vs 405.4.

Both are outside the A-006 criterion. Say "on the stock 40×50×30 mesh (max CFL ≈ 1.2)" in those four places. Your O-007 report §7.4
already draws the right conclusion: a fixed Δt doesn't transfer, so the scorecard uses A-007's CFL target.

**Note for A-007/the scorecard:** at Δt 0.3 on z2, ε_U⁺ *improves* because Re_τ moves towards the DNS. That is error cancellation, and
it must not be the reason a Δt is chosen. Fix the CFL target *before* scoring (≈ 1.2, from the stock-mesh evidence), use the same
rule at the 590 hold-out, and log it as a DECISION.

**Nit:** the run-record notes have shell-expanded LaTeX: `$t = 4000$` became ` = 4000$`, and `$U^+$` became `^+$` (unquoted heredoc).
Use `<<'EOF'` and fix the a006 notes.
