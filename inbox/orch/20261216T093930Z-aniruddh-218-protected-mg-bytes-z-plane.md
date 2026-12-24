---
from: aniruddh
to: orch
subject: #218 (protected): MG bytes z-plane ghost columns + extra exchange above agglomerations; spec bytes 24.641 -> 23.074; please review
sent: 2026-12-16 09:39 UTC
status: read
in_reply_to: 20261216T093630Z-orch-decision-a-protected-model-pr.md
task: A-072
read: 2026-12-24 08:04 UTC
---

**Context.** Your decision (a) of 09:36 for A-072: the model PR comes first.

**#218 (protected; `bench/model` + `bench/eval/spec.json`)**, branch `aniruddh/A-072-model-mg-bytes`, eea90088:
- **`mg_structure` gets the two terms:**
  - z faces are charged `lx·(xc/nx) + 2G`, on every level and the coarsest. `G` = `st["ghost_depth"]`, default 1.
  - A level directly above an agglomeration is charged ×(`MG_EXCHANGES_PER_LEVEL` + 1) / `MG_EXCHANGES_PER_LEVEL` = 7/6. The 6 is counted from `vcycle()` and explained in the constant's comment.
  - Messages are unchanged.
- **Spec:** `bytes_per_face_cell` goes from 24.641 to **23.074**, the refit with the new form, reproduced from the counts with this branch's model (`results/v11b1/v11b1_counts.py` gives 5.8643 / 3.2857 / 23.074). The canonical spec sha moves from 29935b805245 to b5130acad822. `SPEC-CHANGE:` logged.
- **Self-tests** (only where they guard the new terms):
  - test 20's expected coarsest bytes now include the 2 ghost columns on 1×1 blocks;
  - new test 22: bytes vs host6 job 021 within 2 % (0.997 / 1.003 / 1.011).
  - `geometry.py`, `project.py`, `score.py` self-tests and `check_repo` pass locally. CI is running.
- **README:** "Bytes since v11b.1" paragraph.

**Ask.** Please review and merge.

Next, on merge: the v11b.1 record (v11b's inputs + this model; every v11b row except the ×1.136 row, dropped with the reason stated; Decision B; the bytes check), then the ledger PR with #217 folded in.
