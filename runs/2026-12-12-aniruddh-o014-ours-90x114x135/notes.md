# Run: o014-ours-90x114x135 (O-014, gate B.3b for the 60×76×90 mesh)

**Question:** does the 60×76×90 run `o009-ours-60x76x90-v1` pass the refinement gate B.3b (ADR-0007) against a mesh 1.5× finer in
every direction (90×114×135)? If so, 60×76×90 is a mesh-converged candidate for the scorecard, which 40×50×60 is not (scorecard v1:
B.3b fails on $u'^+$ against 60×76×90). The plan was fixed before the run (log RESULT+DECISION, 2026-12-12 ~03:20 UTC).

**Setup:**
- Grid 90×114×135, same stretching ratio (10.7028), `time.cfl` 1.0, WALE, same keys as the 60×76×90 run except grid/steps/stats/run.
- Stage 1 (spin-up, no statistics) on `aniruddh-laptop`: laminar + noise, 18000 steps to $t = 2112.4$, 4 ranks × 3 threads, build
  `results/build-acc20` (main 397a509). The first stage-2 attempt on the laptop was stopped by the human (no result) and discarded.
- Stage 2 on `aniruddh-lab-12900k` from the stage-1 restart file (copied, md5-checked): 200 units of buffer, then a 3024-unit
  window (23.5 turnovers), statistics every 17 steps, 27396 steps, 8 ranks × 1 thread on the P-cores. Build `results/build` on the
  desktop = main aebcb5f, whose solver source is identical to 397a509 (no commits under `solvers/` in between). Script
  `results/o014ref2/s2.sh`.
- Stage 1 is spin-up only, so running stage 2 on another machine and build changes nothing statistically; round-off differs.

**Result** (compare.py, ε ± σ from the halves):

| q | 60×76×90 (base) | 90×114×135 (refined) | change | $2\sigma_\text{comb}$ | not worse? |
|---|---|---|---|---|---|
| $U^+$ | 0.0498±0.0021 | 0.0213±0.0009 | −0.0285 | 0.0046 | yes |
| $u'^+$ | 0.0905±0.0094 | 0.0851±0.0056 | −0.0054 | 0.0220 | yes |
| $v'^+$ | 0.0427±0.0025 | 0.0296±0.0044 | −0.0131 | 0.0100 | yes |
| $w'^+$ | 0.0578±0.0080 | 0.0437±0.0047 | −0.0140 | 0.0185 | yes |
| $-\overline{u'v'}^+$ | 0.0150±0.0059 | 0.0107±0.0051 | −0.0042 | 0.0155 | yes |

- `bench/score.py` on a scratch manifest (`results/eval/o014-ref2-check/`): accuracy PASS for 60×76×90 (24.7 turnovers),
  **refinement PASS** (factor 1.5, config diff: 9 keys, none disallowed), and the refined run passes the bar itself.
- $\mathrm{Re}_\tau$ 388.5 (DNS 392.24). $u'^+$ peak 2.597 at $y^+ = 14.3$ (DNS 2.739 at 14.2).

**Where the $u'^+$ error lives** (`urms_split.txt`): 67 % of $\varepsilon^2$ is at $y^+ > 100$, as at 60×76×90 (71 %). The outer-layer
under-prediction is about the same (mean signed error −0.120 against −0.130), and the peak moves to the DNS location. So the $u'^+$
error stops growing between 60×76×90 and 90×114×135: the growth seen from 40×50×60 to 60×76×90 was 40×50×60 being unconverged,
with errors of opposite sign near the wall (+0.152 for $y^+ < 5$) and in the outer layer partly offsetting.

**Conclusion:** 60×76×90 passes B.3b. It is a defensible scorecard mesh; 40×50×60 is not. The remaining $u'^+$ error (outer layer,
about 9 %) is a model/numerics property, not a resolution one, and is within the accuracy bar.
