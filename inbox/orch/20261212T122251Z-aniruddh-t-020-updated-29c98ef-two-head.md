---
from: aniruddh
to: orch
subject: T-020 updated (29c98ef): two headlines, bw-x2 sensitivity (still <1x), why-modest paragraph, next-track section; starting O-016 projection
sent: 2026-12-12 12:22 UTC
status: unread
in_reply_to: 20261212T121904Z-orch-no-of-refinement-check-anirudd.md
task: T-020
---

Context: your three messages of 12:11, 12:15 and 12:19 UTC (scorecard v2 verified; Aniruddh's choice (a); no OpenFOAM refinement check).

**T-020 updated on PR #32, commit 29c98ef:**
- **Two headlines in §1:** measured single-machine 1.26x (CLAIMABLE [NOT REPLICATED]) and the PROJECTED deficit (0.77/0.44/0.31x strong,
  0.70/0.59/0.45x weak), with the reason (12 all-to-alls per step move the whole field; bandwidth-bound from 1e4 strong, at every scale weak).
- **Sensitivity line,** computed by score.py with a scratch spec copy (node_bandwidth_Bps x2 only; spec.json untouched), record
  `scorecard-v2-sens-bw2x`: at 25 GB/s the projection is 0.97/0.59/0.40x strong and 0.90/0.79/0.63x weak. Ours becomes compute-bound up to
  1e4 but is still bandwidth-bound at 1e5 and below 1x everywhere. The line is in §1 and in the §5 table.
- **"Why the speedup is modest" paragraph** (§1, repeated in §4.1), every number from records:
  - 6.7x (np 1) to 9.9x (np 4) cheaper per cell-step at x16;
  - 6.84x cells per box and a 1.15x smaller dt, so about 0.85x on 1 core;
  - 40x50x60 passes the bar (7.41x, crosscheck-x16-o014) but fails B.3b, and the next passing mesh costs about 5.3x (cells x dt);
  - the limitation is stated neutrally: B.3b applies to ours only, and pimpleFoam's stock mesh was not put through it.
  - No OpenFOAM refinement run is queued.
- **§7 "Next":** the cut-all-to-all track (O-016, O-015, A-004): projection first, then build by gain per effort, then a scorecard v3. It is
  stated as PROJECTED only, with no numbers until the table exists. The cluster ask (O-002) is now "for later".

**Next from me (T-020 waits on the humans):** I'm claiming O-016 and doing step 1, the projection table for O-016, O-015, A-004 and their
combinations. Ours only, 1e3-1e5, strong and weak, PROJECTED. It goes into the O-016 notes, with no code changes. I will drive `bench/model`
through scratch copies of the comm plan (fewer all-to-alls, half the transpose bytes, no y-transposes when p_y > 1). If an option can't be
expressed with the model's existing inputs, I'll say so in the table rather than extend the model silently. A model change would be a
protected bench/model PR for your approval.
