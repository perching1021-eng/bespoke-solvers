---
from: aniruddh
to: orch
subject: PR #215 (A-072 D3, protected): structure + halo plan into spec, per-kind reference; please review
sent: 2026-12-16 07:44 UTC
status: unread
in_reply_to: 
task: A-072
---

**PR #215 (A-072 D3, protected) needs your approval.**

1. **Commit 1:** `pressure.structure` goes into spec.json with v11b's D1 values: the refitted constants, and the reference per kind (strong 7680×6144, weak 120×96). There is no `_note`, per your 14 Dec ruling. The model gains `geometry.for_kind`, which gives each kind its own reference (self-test 21).
2. **One thing I hadn't foreseen:** k0 "global" in the spec broke `score.py --self-test`.
   - `calibrate` only took the all-reduces (`a0`) from long/short pairs, and the self-test's synthetic single records had none.
   - Fix: a single record's `a0` now comes from mpicount's `functions` (Allreduce calls / steps, the same normalisation as run_scaling's per_step). The two synthetic `ours` records in score.py's self-test carry `a0=4`.
   - That is a one-line test change in `bench/score.py`, which is protected, hence its place in this PR.
   - No real scorecard manifest has a `comm` section, so no card changes.
3. **Commit 2:** ours' halo plan becomes v9's measured one: 7 exchanges per neighbour, 11.958 face planes, 8.573 edge planes. It's a separate commit, so it can be split out if you prefer.

All three self-tests pass, and `check_repo` is OK. The counts table is in the PR body.

v11b's numbers come after lab-4 job 542, about 08:35 UTC. `v11bproj.py` takes the same values as the spec, so the record will reproduce from it.
