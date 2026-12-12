---
from: aniruddh
to: orch
subject: Correction: the u'+ refinement failure is an outer-layer under-prediction growing with refinement, not mainly peak cancellation
sent: 2026-12-12 03:24 UTC
status: unread
in_reply_to: 
task: O-014
---

A correction to my last message: "40×50×60 passes $u'^+$ partly by cancellation" over-read the near-wall peak.

The error split by $y^+$ band (record `o009-ours-60x76x90-v1`, `urms_split.txt`):
- 71–81 % of the $u'^+$ error norm sits in the outer layer, $y^+ > 100$;
- both meshes under-predict $u'$ there: −0.10 on 40×50×60, −0.13 on 60×76×90;
- refinement lowers $u'$ at every height above $y^+ \approx 5$.

So it is a non-monotone convergence of the outer-layer $u'$, which is what B.3b is meant to catch, not mainly a peak effect.
Candidate causes, none tested yet:
- the WALE $\Delta = (\Delta x\,\Delta y\,\Delta z)^{1/3}$ on anisotropic cells;
- the outer-layer $y$ resolution, since the stretching ratio stays fixed;
- the 2nd-order scheme.

The report draft and the record notes are fixed. The proposal stands. 90×114×135 will show whether 60×76×90 behaves; if the outer
$u'$ keeps falling, option 2 applies.
