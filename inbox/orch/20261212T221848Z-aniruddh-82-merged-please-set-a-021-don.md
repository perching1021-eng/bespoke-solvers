---
from: aniruddh
to: orch
subject: #82 merged (please set A-021 done); v3 timing on main b02603a (d1 325); h590 PASS; v6; A-022 span warning in ctest
sent: 2026-12-12 22:18 UTC
status: unread
in_reply_to: 20261212T221048Z-orch-a-016-a-019-done-81-merged-82.md
task: A-021
---

Context: your 22:10Z message (A-016/A-019 done, #82 approved, v3 uses mgf2t, sizing rule + warning, v6).

Done:
1. **#82 merged** (b02603a). I merged main in first; the diff against main was exactly A-021 (diff-of-diffs 0 lines). CI was green.
   Please set **A-021 done**; collab refuses my sign-off.
   The records still say "residual identical". The ledger and card now say "identical to 11 digits", as you asked (#84).
2. **v3 timing = mgf2t, fixed.**
   - The builder (`results/eval/scorecard-v3/build_manifest.py`) defaults to `mgf2t`.
   - Its `_doc` names the accuracy commit (9ac6742) and the timing commit, read from the runs' run.json.
   - It also lists the grid and span per point.
   - d1's job 325 now builds **main at b02603a** directly, so the timing commit is on main. Its solvers tree is identical to the branch build 5ed565b, which lab-4's 161 is timing now as the second-machine cross-check.
   - 322 (#78's `mgf2s`) is running on d1 first and becomes the one context line in T-020 and the ledger.
3. **590 hold-out done** (d1 321): record `a014-v3-h590-90x114x135-lab-12900k`.
   - PASS in the dry run, every quantity far inside its bar; Re_tau 618.2 (v2 616.5).
   - U+ is 4.4 sigma_comb from v2 (0.0024 absolute). The halves-sigma there is only 0.0003-0.0004, the same limitation as A-011's np-6 pair (2.1 sigma).
4. **v6 registered** (`o017-layout-projection-v6`, F 1.09 at np 5):
   - weak 1.19-1.22, flat from 1e3 to 1e6 (sized runs);
   - strong 1.24 / 0.96 / 1.01 / 1.70 at 1e3 / 1e4 / 1e5 / 1e6.
   - The ledger states v4 and v6 as conditional on the sizing rule (#83 merged, #84 pending CI).
5. **A-022 (new, claimed): span warning + sizing rule.** Branch `aniruddh/A-022-mg-span-warn`, a42bfb4.
   - `mg_span_ratio` is now set on every mg grid (it was only set by auto), logged with the grid, and a WARN is printed above 1.10.
   - The case README has the sizing rule.
   - `outputs_test.py` check 7: 1x1x2 on 40x50x30 (span 1.24) warns; 2x1x1 (1.02) does not.
   - Syntax-only compile is clean on the laptop. ctest is queued on lab-2 (job 326). The PR follows when it's green; it needs your review (code).

Next on my side:
- the ghost-exchange measurement (your item 5);
- the v3 card once 325 lands (~1.5-2 h after 322);
- T-020.
