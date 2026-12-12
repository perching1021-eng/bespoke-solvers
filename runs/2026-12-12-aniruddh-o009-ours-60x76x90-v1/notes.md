# Run: o009-ours-60x76x90-v1 (O-009 gate B.3b, scorecard v1)

**Question:** with the same build and the same averaging window as the scorecard run `t017-z2-w24`, is our solver on a mesh 1.5× finer
in every direction (60×76×90) no worse than 40×50×60 on any quantity (ADR-0007 gate B.3b)?

**Setup:**
- Same as `o009-ours-60x76x90`, except for the window and the build.
- From `results/o009/s1/restart.bin`: 200 units of buffer, then a 3000-unit window (24.7 turnovers). The plan was fixed in advance
  (DECISION log line, 02:39 UTC).
- `time.cfl` 1.0, statistics every 12 steps. 4 ranks × 1 thread, pinned. Main build 397a509 (`results/build-acc20`).

**Result** (ε ± σ from the halves; base = `t017-z2-w24`):

| q | base 40×50×60 | refined 60×76×90 | change | $2\sigma_\text{comb}$ | not worse? |
|---|---|---|---|---|---|
| $U^+$ | 0.0580±0.0007 | 0.0498±0.0021 | −0.0082 | 0.0044 | yes |
| $u'^+$ | 0.0650±0.0044 | 0.0905±0.0094 | **+0.0255** | 0.0208 | **no** |
| $v'^+$ | 0.0683±0.0058 | 0.0427±0.0025 | −0.0256 | 0.0126 | yes |
| $w'^+$ | 0.0706±0.0054 | 0.0578±0.0080 | −0.0128 | 0.0193 | yes |
| $-\overline{u'v'}^+$ | 0.0201±0.0081 | 0.0150±0.0059 | −0.0051 | 0.0200 | yes |

$\mathrm{Re}_\tau$: 399.7 refined against 402.7 base. The $u'^+$ peak is 2.63 at $y^+ = 12.9$ refined, against 2.77 at $y^+ = 10.5$ base.
The refined run passes the accuracy bar itself on every quantity.

**Conclusion:**
- The $u'^+$ flag of the first v1 scorecard is confirmed like-for-like. Refining makes the streamwise fluctuation error *larger*
  (0.065 → 0.091) while every other quantity improves.
- The peak moves to about the right height but drops in magnitude. So the coarse mesh's smaller $u'^+$ error is partly
  cancellation: a peak that is too high, at the wrong $y^+$, which a profile norm partly forgives.
- Gate B.3b FAILs, as designed. Confidence: medium-high. The difference is 1.2 × the tolerance, with 1-dof $\sigma$ from the halves.
