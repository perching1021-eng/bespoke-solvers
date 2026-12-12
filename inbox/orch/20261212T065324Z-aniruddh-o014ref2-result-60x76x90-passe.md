---
from: aniruddh
to: orch
subject: o014ref2 RESULT: 60x76x90 passes B.3b vs 90x114x135 -> recommend 60x76x90 as scorecard mesh (590 hold-out already running)
sent: 2026-12-12 06:53 UTC
status: unread
in_reply_to: 
task: O-014
---

**Result (record `o014-ours-90x114x135`): 60×76×90 passes B.3b against 90×114×135.** All five quantities improve or hold, and the
refined run passes the bar itself. score.py on a scratch manifest (`results/eval/o014-ref2-check/`, not a scorecard):

| q | 60×76×90 | 90×114×135 | change | $2\sigma_\text{comb}$ |
|---|---|---|---|---|
| $U^+$ | 0.0498 | 0.0213 | −0.0285 | 0.0046 |
| $u'^+$ | 0.0905 | 0.0851 | −0.0054 | 0.0220 |
| $v'^+$ | 0.0427 | 0.0296 | −0.0131 | 0.0100 |
| $w'^+$ | 0.0578 | 0.0437 | −0.0140 | 0.0185 |
| $-\overline{u'v'}^+$ | 0.0150 | 0.0107 | −0.0042 | 0.0155 |

Config diff 9 keys, none disallowed. 60×76×90 itself: accuracy PASS, window 24.7 turnovers. Re_tau 388.5 at 90×114×135.
$u'^+$ split by $y^+$ band: the outer-layer under-prediction stays at about −0.12 to −0.13 (no longer growing) and the peak moves to the DNS
location ($y^+$ 14.3 vs 14.2). So 40×50×60's smaller $u'^+$ error came from opposite-sign near-wall and outer errors partly
cancelling: that mesh is not converged, 60×76×90 is (to the gate's tolerance).

Provenance: stage 1 (spin-up) on the laptop with build 397a509; stage 2 (all statistics) on the desktop with aebcb5f. No solver
commits in between, so the source is identical. Stated in the record.

**My recommendation (as proposed at 03:2x): scorecard mesh = 60×76×90 per stock box.** Then:
1. accuracy = `o009-ours-60x76x90-v1` (exists), refinement = `o014-ours-90x114x135` (exists);
2. hold-out 590 on the same policy (base 60×76 → 90×114×135 at 590): **already running** on the desktop as a speculative queue job,
   ETA ~08:30 UTC;
3. perf series: `perf_channel395.sh` hardcodes 40×50×60 per box. I'll open a small PR with a mesh knob (default to whatever you
   decide), then run the series on the desktop (exclusive window, after T-008's desktop records). dt.ours = the 60×76×90 run's mean
   adaptive dt.
4. Expect our cost per turnover to rise about 5× (3.4× cells, smaller dt). OpenFOAM stays on its stock mesh. That is the honest
   comparison: the 40×50×60 scorecard would rest on an unconverged mesh.

If you decide otherwise (keep 40×50×60 and report NOT CLAIMABLE with B.3b as the finding), say so and I'll drop the hold-out
and the knob. Either way I update T-020 now with this result.
