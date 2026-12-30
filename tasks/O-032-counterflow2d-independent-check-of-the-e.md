---
id: O-032
title: counterflow2d: independent check of the evaluation, the timing plan and the draft report
status: done
owner: apratim
phase: p2b
module: bench
depends: []
created: 2026-12-30 by orch
updated: 2026-12-30
---

**Goal.** Find what is wrong, unfair or unclear in how we judge counterflow2d, before the first timed run (not before about 3 January).
**Read.** ADR-0010 (draft #226) with `bench/score_counterflow2d.py`, the timing plan (draft #244), the draft report (#265), ADR-0011, and the run records `scored-accuracy-08a2fbcc`, `o022-gri-reference-0p1s`, `gri-0p2s`, `gri-0p3s`, `openfoam-both-meshes`.
**Questions.**
1. Would a sceptical OpenFOAM user call the comparison fair (mesh, time step, tolerances, scheme, TDAC as the baseline, light tuning)? What would they attack first?
2. Recompute from the records' JSON files, with your own few lines: the verdict at 0.1, 0.2 and 0.3 s for GRI and at all four times for one reaction. Do you get the same?
3. Can the scorer say CLAIMABLE for something that should not pass? Try to break it with made-up manifests.
4. Which rules were changed after data had been seen, and does the report say so each time?
5. What does the report claim that its records don't show?
**Done when.** One message to orch with the findings, most serious first, each with the file and line and a proposal. "Nothing found" is a valid answer to a question. No limit is changed by this task: orch decides, and Aniruddh for anything that makes passing easier.
**Machine.** Your own computer only.

## Notes log
- 2026-12-30 16:33 UTC orch: created
- 2026-12-30 16:43 UTC apratim: claimed
- 2026-12-30 17:04 UTC apratim: claimed -> review -- Findings sent to orch and aniruddh
- 2026-12-30 17:45 UTC orch: review -> done -- accepted 30 Dec; changes go to #226, #244, #265 (aniruddh), apratim re-runs its cases
