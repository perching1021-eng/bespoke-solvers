# Run: o019-h1-h3-h4-lab-12900k-2 (O-019: statistic, SGS strength and box size; why ours needs more cells than pimpleFoam)

**Question.** Three hypotheses for the cell ratio (task O-019), each with a test pre-registered in the O-019 task note (06:2x UTC, before
the job was queued): H1, our centre-averaged statistic filters $\langle u'u'\rangle$ and $\langle w'w'\rangle$; H4, the tutorial's
$4\delta \times 2\delta$ box truncates the outer large scales (the $u'^+$ refinement failure); H3, more dissipation would help $w'^+$
(Cw diagnostic, not a fix).

**Setup.** Lab-2 job 348 (`348-X-o019-m2.sh`, log `job-348.log`), untimed, two lanes of 3 P-cores. Build: branch
`aniruddh/O-019-face-variance` 03e8e12 = main 4ce3d82 + face accumulators in `Stats` (`profile.csv` unchanged; `profile_face*.csv` adds
$uu$, $ww$ from $u$, $w$ at their own faces). ctest `solver_outputs` (incl. the new check 8) and `solver_restart` pass. Runs:

| run | mesh / box | start | steps, statistics | config |
|---|---|---|---|---|
| R1-acc | 60x76x90, 4x2x2 | o016 restart | v4 acc recipe exactly (18 923, from 1183 every 12) | mg keys, np 3 1x1x3 |
| R2-z2 | 40x50x60, 4x2x2 | t017 z2-s1 | 11 030, every 7 | defaults (FFT), cfl 1 |
| R3-stock | 40x50x30, 4x2x2 | t017 stock-s1 | 13 540, from 3390 every 7 | defaults, Cw 0.325 |
| R6 / R7 | 40x50x30 | t017 stock-s1 | as R3 | Cw 0.5 / 0.2 |
| R4-ctl | 40x50x60, 4x2x2 | laminar | 29 600, from 18 500 every 7 | defaults |
| R5-big | 64x50x96, 6.4x2x3.2 (same Δx, Δz, y grid) | laminar | as R4 | defaults |

**Check:** R1's `restart.bin` is IDENTICAL to v4's acc gate run and its `profile*.csv` data rows are identical (only the commit in the
`# solver:` line differs). So R1's `profile_face*.csv` is the face statistic of the v4/v5/v6 acc gate run itself.

**Results** (ε (σ) against MKM 395 with `compare.py`'s functions, own $u_\tau$; `eval348.py`, `eval348.json`):

| run | statistic | Re_τ | window τ | U+ | u'+ | v'+ | w'+ | uv+ |
|---|---|---|---|---|---|---|---|---|
| R3 stock | centre | 389.2 | 23.4 | 0.0241 | 0.0724 (0.0044) | 0.1564 | 0.1986 (0.0052) | 0.0211 |
| R3 stock | face | | | | 0.0856 (0.0043) | | **0.1397** (0.0053) | |
| R7 Cw 0.2 | centre | 394.0 | 22.5 | 0.0356 | 0.0632 | 0.1497 | 0.2025 (0.0040) | 0.0217 |
| R6 Cw 0.5 | centre | 376.0 | 24.7 | 0.0181 | 0.1124 | 0.1847 | 0.2196 (0.0056) | 0.0418 |
| R2 z2 | centre | 402.7 | 24.1 | 0.0579 | 0.0626 (0.0054) | 0.0721 | 0.0746 (0.0089) | 0.0204 |
| R2 z2 | face | | | | 0.0474 (0.0052) | | 0.0615 (0.0089) | |
| R1 acc | centre | 399.0 | 24.8 | 0.0479 | 0.0842 (0.0064) | 0.0436 | 0.0587 (0.0063) | 0.0151 |
| R1 acc | face | | | | 0.0671 (0.0063) | | 0.0523 (0.0063) | |
| R4 ctl 4x2x2 | centre | 401.9 | 24.6 | 0.0563 | 0.0636 (0.0112) | 0.0679 | 0.0720 (0.0093) | 0.0194 |
| R5 big 6.4x2x3.2 | centre | 404.4 | 22.8 | 0.0619 | 0.0715 (0.0042) | 0.0655 | 0.0584 (0.0056) | 0.0213 |

Mean signed $u'^+$ error by $y^+$ band [0,5) [5,30) [30,100) [100,∞), centre statistic: R4 +0.144, +0.045, −0.065, **−0.100**;
R5 +0.153, +0.022, −0.092, **−0.110**. Face statistic: R4 … −0.072, R5 … −0.081.

**Verdicts (by the pre-registered rules):**
- **H1 MATERIAL, not sufficient alone.** At 40x50x30 the face statistic lowers ε $w'^+$ by 0.059 (rule: ≥ 0.04). Face ε + 2σ = 0.1503
  against the bar 0.1447: still fails, by 0.006 (snapshot prediction was 0.157). Face $u'^+$ gets *worse* at 40x50x30 (0.072 → 0.086;
  the near-wall overshoot grows) and better at 40x50x60 (0.063 → 0.047) and 60x76x90 (0.084 → 0.067).
  B.3b(a) on $u'^+$ for 40x50x60 → 60x76x90 (R2 → R1) fails with either statistic: centre +0.0216 vs $2\sigma_\text{comb}$ 0.0167;
  face +0.0197 vs 0.0163. So H1 does not fix the refinement failure.
- **H4 (box size) REJECTED.** Same spacing in a box about MKM's size changes the outer $u'^+$ band by −0.010 (rule: |Δ| < 0.03 rejects);
  ε $u'^+$ 0.0715 vs 0.0636 (Δ within $2\sigma_\text{comb}$ 0.024). This matches the literature prior noted before the result
  (Lozano-Durán & Jiménez 2014: boxes down to $\pi h \times \pi h/2$ change the fluctuations only slightly). The outer $u'^+$ deficit of
  about 0.1 is not a box effect. Deviation from the pre-registration: R5's statistics started at t = 4628, not after ≥ 5000 units
  (the early laminar steps were shorter than I assumed); its halves agree (σ 0.0042), so it was developed.
- **H3 REJECTED for $w'^+$.** Cw 0.5 makes ε $w'^+$ worse by 0.021 (> $2\sigma_\text{comb}$ 0.015) even though its Re_τ drops to 376
  (more dissipation lowers $u_\tau$, as in pimpleFoam). Cw 0.2 is no different from 0.325 (+0.004, within 0.013). More (explicit)
  dissipation does not buy $w'^+$ for ours.

**Not used for any gate.** These are diagnostics; any result-changing proposal is its own pre-registered card.
