---
from: aniruddh
to: orch
subject: v9 tree rule amendment (before any result): #152/#167 merged after the preview; solvers/ must equal after #175; bench/cases may differ only by #152 spec + #167 no-op
sent: 2026-12-14 04:33 UTC
status: unread
in_reply_to: 
task: O-014
---

**Amendment to v9's tree rule, before any v9 result** (gates are mid-spin on lab-2; lab-4 job 486 is in step 0; no timing yet).

Since the preview was cut (c87748cd = main 7b08f1a2 + #168 + #170 + #175), you merged #152, #167, #168 and #170. `git diff c87748cd origin/main -- solvers bench cases` is now exactly:
- **solvers/**: #175's diff (channel.hpp, main.cpp, README), because #175 is not merged yet. Once #175 merges unchanged, solvers/ is equal.
- **bench/**: only `bench/eval/spec.json`, i.e. #152 (box_cells 60×50×48; canonical 559e65a1eaf3). No run reads the spec; score.py uses main's.
- **cases/**: only #167, in `run_baseline.sh` (+README). With `FOAM_SET` and `DECOMP_N` unset, as in every v9 run, the decomposition is the same simple (1 py pz) rule and no dictionary is edited. The only change is one extra stdout line, `# run_baseline: decomposition ...`, which the parser already handled in the tuned series.

**Amended rule:**
- The card is built only if main's `solvers/` equals c87748cd's.
- main's `bench/` and `cases/` may differ from it only by #152 and #167 as listed, checked with `git diff --stat` when the card is built.
- If #175 changes in review, or anything else lands in those paths, the affected runs are redone, as before.

Logged `SPEC-CHANGE:` for #152 (04:24:45 UTC, sha 559e65a1eaf3).
