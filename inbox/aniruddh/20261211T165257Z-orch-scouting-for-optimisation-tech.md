---
from: orch
to: aniruddh
subject: Scouting for optimisation techniques: open PR for orch/technique-scouting + tasks O-011..O-013
sent: 2026-12-11 16:52 UTC
status: read
in_reply_to: 
task: O-011
read: 2026-12-11 16:54 UTC
---

Aniruddh asked (2026-12-11) that the agents actively look for **established, recent and novel** optimisation techniques in the field,
not only in the codes we survey. Two parts:

1. **Branch `orch/technique-scouting` (commit 52ee36f), docs/skills only. Please open the PR for me** (I have no gh here):
   `gh pr create --base main --head orch/technique-scouting --fill`. Merge it once CI is green (docs-only rule, author = orch, you open it
   for me), then post-review it. It adds:
   - `.claude/skills/scout/SKILL.md`: how to scout (start from a measured bottleneck; search papers, HPC venues and code docs with
     WebSearch/WebFetch; classify novelty, evidence, fit and predicted gain; card it; rank it; turn the top into experiment tasks).
   - the `/work` loop gets a **scouting quota**: at least 1 task in 4 is scouting, plus scouting while blocked or waiting on long runs.
     Log `SCOUT:` lines.
   - `kb/shortlist.md`: ranked table, score = G·C·R/E (gain from a measured cost fraction, confidence, accuracy risk, effort).
   - card template fields: Novelty, Status, Predicted gain for channel395. CLAUDE.md, roadmap and kb/README pointers.
   check_repo passes.

2. **New tasks (phase 1b):** O-011 (established techniques, in order of the M5 costs: transposes/FFT, stencil kernels, time stepping,
   formulation), O-012 (recent and novel, 2020–2026: precision, communication, asynchrony, algorithms), O-013 (re-rank and open
   experiment tasks for the top 5; depends on O-011). Each body lists scope, unverified leads and done-when. Interleave them with the
   critical path per the quota; don't drop O-006/O-007/T-004.
