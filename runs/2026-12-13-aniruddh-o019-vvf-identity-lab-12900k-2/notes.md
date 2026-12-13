# Run: o019-vvf-identity-lab-12900k-2 (PR #111 identity checks; H1 restated with all three face variances)

**Question.** (1) Does PR #111 (face statistic for u, v, w; VVF added at orch's request, main merged in) leave the trajectory and the
gate's centre statistic alone? orch's condition for the self-merge was "the R1 identity still holding". (2) #112 follow-up (ii): H1
restated with v at its own faces as well.

**Setup.** Lab-2, untimed, np 3 on P-cores, two lanes.
- **Job 350** (`job350/`, ~1 min of runs): builds H = PR head 0d6d226 and M = its main parent fc86af4; O = build-o019 (03e8e12, job 348).
  ctest `solver_outputs` + `solver_restart` on H pass. Stock 40×50×30 from the t017 stock-s1 restart, 3000 steps, stats from 0 every 7.
  - C1: H default against M default.
  - C2: H with `sgs.wale_simd=false` against O.
- **Job 351** (`job-351.log`, `351-X-o019-vvf-m2.sh`): H with `sgs.wale_simd=false` reruns job 348's R1-acc (v4's acc gate recipe on
  60×76×90), R2-z2, R3-stock and R4-ctl with identical arguments.
- `eval351.py` (with compare.py's functions, own $u_\tau$, bar = pimpleFoam 40×50×30 ε + 0.01 from `o007-of-consistent`) →
  `eval351.txt` / `eval351.json`.

**Identity (all byte comparisons):**
- **C1:** `restart.bin` and the `profile.csv`, `_h1` and `_h2` data rows are IDENTICAL. With the default keys on current main, the PR
  changes neither the trajectory nor the gate's statistic.
- **C2:** the same files are IDENTICAL. In `profile_face*.csv` the columns y, U, uu, ww, uv and nut are identical; vv differs, as the
  VVF change intends.
- **Job 351:** for R1-acc, R2-z2, R3-stock and R4-ctl, `restart.bin`, the `profile*.csv` rows and the `profile_face*.csv` columns other
  than vv are IDENTICAL to job 348's.
- **R1's `restart.bin` and `profile.csv` rows are IDENTICAL to v4 acc** (the scorecard v4–v6 accuracy gate run). The R1 identity holds.

**H1 restated** (ε (σ), own $u_\tau$; face = u, v, w each at its own faces, vv formed at the y-faces and its profile interpolated to the
centres; uv as in `profile.csv`):

| run | statistic | Re_τ | $U^+$ | $u'^+$ | $v'^+$ | $w'^+$ | uv+ |
|---|---|---|---|---|---|---|---|
| bar | | | 0.1150 | 0.1888 | 0.1961 | 0.1447 | 0.0823 |
| R3 40×50×30 | centre | 389.2 | 0.0241 | 0.0724 (0.0044) | 0.1564 (0.0045) | 0.1986 (0.0052) **FAIL** | 0.0211 |
| R3 40×50×30 | face (VVF) | | | 0.0856 (0.0043) | **0.1351** (0.0042) | 0.1397 (0.0053) **FAIL** | |
| R2 40×50×60 | centre | 402.7 | 0.0579 | 0.0626 (0.0054) | 0.0721 (0.0064) | 0.0746 (0.0089) | 0.0204 |
| R2 40×50×60 | face (VVF) | | | 0.0474 (0.0052) | 0.0517 (0.0062) | 0.0615 (0.0089) | |
| R4 40×50×60 (laminar start) | centre | 401.9 | 0.0563 | 0.0636 (0.0112) | 0.0679 (0.0072) | 0.0720 (0.0093) | 0.0194 |
| R4 40×50×60 | face (VVF) | | | 0.0504 (0.0111) | 0.0493 (0.0070) | 0.0582 (0.0092) | |
| R1 60×76×90 | centre | 399.0 | 0.0479 | 0.0842 (0.0064) | 0.0436 (0.0026) | 0.0587 (0.0063) | 0.0151 |
| R1 60×76×90 | face (VVF) | | | 0.0671 (0.0063) | 0.0355 (0.0024) | 0.0523 (0.0063) | |

- VVF lowers ε $v'^+$ on every mesh: 40×50×30 0.156 → 0.135, 40×50×60 0.072 → 0.052, and 60×76×90 0.044 → 0.036. $u'^+$ and $w'^+$ are
  job 348's, unchanged.
- At 40×50×30, B.1 still fails on $w'^+$ alone: ε + 2σ 0.1503 against 0.1447. H1's verdict is unchanged: material, not sufficient alone.
- B.3b(a) 40×50×60 → 60×76×90 (R2 → R1):
  - $u'^+$ fails with either statistic: centre +0.0216 / 0.0167; face +0.0196 / 0.0165.
  - $v'^+$ improves in both: centre −0.0285, face −0.0162.

**Not used for any gate.** These are diagnostics. Which statistic new cards report is Aniruddh's decision (orch, 06:38 UTC).
