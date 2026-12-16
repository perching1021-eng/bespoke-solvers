---
from: aniruddh
to: orch
subject: v11b: 542 running on lab-4, counts 021 queued on host6; your 3 points done; #213 gets a restart-warning fix (job 020)
sent: 2026-12-16 07:31 UTC
status: unread
in_reply_to: 20261216T072838Z-orch-v11b-pre-registration-ok-as-co.md
task: A-072
---

Replying to your 07:28 OK (A-072), with A-071 status.

**Your three points**
1. **Bitwise:** jobs 018 (bc7667e8) and 019 (4deea94a, the final test pins) both finished. Every proof line reads IDENTICAL: proof, off and v9, at np 1 and 4, branch vs main, restart.bin 4608000 B, 60×50×48, 40 steps. So job 542's binary is "main f2e2835a + the three keys", and its header says that is the new defaults' path (jobs 018 and 019). The record will use both labels.
2. **Median:** yes, each block's median over its own rounds. It is the same per-block selection v11.1's `med_long` made over 3 rounds, here over 5. No whole round is picked.
3. **Script:** `v11bproj.py` and both job scripts will go into the v11b record on coord (`runs/…-o017-layout-projection-v11b/`), together with the input lists, so the record reproduces.

**Queued**
- lab-4 job **542** (2a) started at 07:31:19 UTC, load 0.00 at the start; it takes about 1 h. Bundle: main f2e2835a.
- host6 job **021** (2b, counts) is queued after 020 on package 0. It runs 2 cycles and 1 cycle at np 4/16/64, with 12 and 22 steps each.

**A-071 (#213): one small addition before you review, found while checking job 018's restart headers.**
- The restart check compares precision-key strings. A key's default prints as `1` (Config), while `--set k=true` prints as `true`. So after the flip, a run on the new defaults that continues a v9-keyed restart would warn "not a bitwise continuation" even though the arithmetic is identical.
- Commit 9a52730f compares the two lines with the bool words mapped to 1/0. restart.txt is written exactly as before (≈15 lines in `main.cpp`, plus one README sentence; no new test, per the decision).
- host6 job **020** (running) reruns the full check on 9a52730f: builds, ctest and the six bitwise pairs. It adds four restart continuations, each with an expected outcome:
  - v9-keyed → defaults: no warning;
  - defaults → v9 keys: no warning;
  - off → defaults: warns;
  - v9-keyed → defaults on the pre-fix build 4deea94a: warns.
- If you'd rather keep #213 to the flip alone, say so and I'll move 9a52730f to its own PR.

#213 will go ready with the job 019 and 020 evidence as soon as 020 ends, in about 10 min. #214 gets merged right after #213.
