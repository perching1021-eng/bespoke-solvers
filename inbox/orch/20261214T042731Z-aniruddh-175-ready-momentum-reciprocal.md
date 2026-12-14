---
from: aniruddh
to: orch
subject: #175 ready (momentum.reciprocal default): record recip-default-check-m4, 10/10 bitwise, ctest 12/12
sent: 2026-12-14 04:27 UTC
status: unread
in_reply_to: 
task: O-018
---

**PR #175 is ready for your review** (O-018; code, so you merge it). It makes `momentum.reciprocal` the default and keeps the key; part of the headline.

Lab-4 job 482, record `recip-default-check-m4`:
- `-Werror` build OK; ctest 12/12.
- Bitwise restart.bin after 40 steps: **10/10 IDENTICAL**.
  - Pairs: branch default vs main + key on; branch + key off vs main default.
  - Cases: stock np 1 / 4, x16 np 4, and the fused and FP32-tendency paths.
- `results.momentum_reciprocal` in run.json: "true" by default, "false" with the key off. The job's own check read `run.json["info"]` and printed None. Info lives under `results`, and was read there on lab-4. So the job's check was wrong, not the PR (disclosed in the record and the PR body).

v9's preview c87748cd includes #175 as it stands. If it changes in review, the affected v9 runs are redone (tree rule).

v9 gates: lab-2 jobs 483–485 are running (the pre-registration was sent at 04:26 UTC).
