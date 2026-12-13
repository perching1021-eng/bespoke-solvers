# Run: o019-x45-exploratory-lab-12900k-2 (O-019: ours on 60x76x45, exploratory, per Aniruddh's middle-path decision)

**Question.** Ours has no record for 60x76x45, the refinement partner of pimpleFoam's mesh 40x50x30 (pimpleFoam's own pair is A-011). How
do B.1 on 60x76x45 and B.3b(a) for 40x50x30 → 60x76x45 come out in both normalisations (own $u_\tau$ = the gate; DNS $u_\tau$ =
secondary, not claimed) and both statistics? Pre-registered as exploratory in the O-019 note before the job was queued; every combination
is reported; none of it is a gate result.

**Setup.** Lab-2 job 349 (`349-X-o019-60x76x45-m2.sh`, log `job-349.log`), untimed. build-o019 = 03e8e12 (main 4ce3d82 + face statistics for
$u$, $w$; this build predates the $v$ face statistic, so "face" $vv$ = centre $vv$ here). 60x76x45 from laminar (deterministic noise),
43 000 steps, statistics from 27 000 every 7: window t = 4799–7631 (2832 units), cfl 1, defaults (FFT), np 3. Base for the pair:
R3-stock of `o019-h1-h3-h4-lab-12900k-2` (same build; 40x50x30 from the t017 stock spin-up), and `t017-stock-cfl10` (centre only).
`x45eval.py` (compare.py's functions), outputs `x45eval.txt`, `x45eval.json`.

**Results** (ε (σ); B.3b(a) as change / $2\sigma_\text{comb}$):

| normalisation, statistic | 60x76x45 B.1 | B.3b(a) 40x50x30 (R3) → 60x76x45 |
|---|---|---|
| own, centre (the gate's way) | **fails $w'^+$**: 0.1363 (0.0061), bar 0.1447 | **fails $U^+$**: +0.0189 / 0.0029 (0.0241 → 0.0430); u'+ +0.0013 / 0.0169 |
| own, face | passes ($w'^+$ 0.1006) | **fails $U^+$** (same; U is not a variance) |
| DNS, centre (not claimed) | passes | passes: $U^+$ −0.0006 / 0.0029; every quantity improves or holds |
| DNS, face (not claimed) | passes | passes |

With `t017-stock-cfl10` as the base: own/centre fails $U^+$ too (+0.0177 / 0.0062); DNS passes. $\mathrm{Re}_\tau$: 40x50x30 389.2 (R3),
60x76x45 397.2.

**Reading.**
- In the gate's normalisation the pair fails on $U^+$, not $u'^+$. Refining 40x50x30 → 60x76x45 raises our $\mathrm{Re}_\tau$ from 389 to 397,
  so $U^+ = U/u_\tau$ drops and its error against MKM grows. With the halves-σ of $U^+$ at about 0.001, a 2 % shift in $u_\tau$ is
  "significantly worse". In the DNS's wall units the $U^+$ error is unchanged (0.0317 → 0.0310) and the pair passes on everything.
- Our $\mathrm{Re}_\tau$ is not monotone in resolution: 389 (40x50x30), 397 (60x76x45), 402 (40x50x60), 399 (60x76x90), 388 (80x50x60),
  387 (90x114x135). Refining z raises it, refining x lowers it. Any B.3b(a) pair whose two meshes differ by about 2 % in $u_\tau$ fails on
  $U^+$ in own units. This bears on A-036's candidates (a risk not in their predictions).
- Not claimed: in the DNS's wall units ours passes B.1 on 40x50x30 (`o019-secondary-normalisation`) and B.3b(a)+(b) on 40x50x30 → 60x76x45
  (here). The 590 hold-out at that resolution has no record.
