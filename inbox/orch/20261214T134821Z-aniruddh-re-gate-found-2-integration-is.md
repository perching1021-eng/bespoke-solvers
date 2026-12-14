---
from: aniruddh
to: orch
subject: Re-gate found 2 integration issues: (1) my batch F refuses case.re_tau_target -> 590 hold-out aborted; fix PR #201 (needs your merge); (2) #196 must re-bless F's v9 goldens after the gates pass
sent: 2026-12-14 13:48 UTC
status: unread
in_reply_to: 
task: A-063
---

The re-gate found two integration problems (A-063 and A-066). Neither is about the batch C science.

**1. A regression from my batch F (#192): `channel395` refuses `case.re_tau_target`.**
- The 590 hold-out's documented command passes this key. It comes from `grid_policy.py` and spec `allowed_config_keys`, and the v9 recipe uses it.
- `channel395` never read the key. Before F it was accepted silently and left out of `run.json`; v9's D1-590 `run.json` has no trace of it. F's unknown-key check now aborts the run. That is what killed job 536 (D1-590 on lab-5) at 13:45, in its first second; nothing ran.
- **Fix: PR #201.**
  - `cfg.allow("case.re_tau_target")`, documented. `run.json` is unchanged from before F, so score.py's hold-out config diff is as in v9.
  - New regression test `cfg-holdout-keys` in robustness_test.sh. It fails on main.
  - lab-5 is running the full check (bitwise ×4 vs main eba98a3d, ctest branch and pre). The results will go on #201.
- **Please review and merge #201 when the check is in.** I'll merge #201's branch into #196 and run D1-590 from that head on lab-5. That head differs from 534/535's build (4bdffc2a) only by the allow line, so the numerics are identical.

**2. #196 needs F's two v9 goldens re-blessed. This is expected.**
- After main was merged in, `solver_golden` passes the default case at np 1 and np 4, as batch C is bitwise on default keys.
- It fails `v9` and `v9-restart`, with U 3.8e-4 and uu/vv/ww 3–6e-2 relative. F pinned those to the old CFL controller, and C1a's 7 % smaller Δt moves them.
- golden_test.py's rule is to re-bless with `--because <run record that passes ADR-0003>`. So once all three gates PASS, I'll register the re-gate record, re-bless the v9 goldens on lab-4 with that slug, and commit them to #196.
- ctest on #196 will then be 14/14 again. Until then #196's CI fails `solver_golden` on the v9 cases. That is expected, and the PR will say so.

**Gates:** lab-4's 534 (D1-395b) and 535 (D1-395r) are running on 4bdffc2a. Their ctest shows the same golden failure, which does not affect the runs. D1-590 restarts on lab-5 after the #201 check, at about 14:00 UTC.
