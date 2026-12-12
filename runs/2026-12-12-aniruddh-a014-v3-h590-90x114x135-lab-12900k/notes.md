# Run: a014-v3-h590-90x114x135-lab-12900k (scorecard v3's Re_tau 590 hold-out with the multigrid pressure solve)

**What:** scorecard v3 (A-014) uses `poisson.solver=mg` throughout, at ADR-0009's amended operating point: 2 fixed V(2,1) cycles per solve
(`mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`). This is its hold-out case. It repeats v2's stage 2 (`o014h590`) with only the pressure
solve changed.

**Setup:**
- Machine `aniruddh-lab-12900k` (d1), queue job 321 (`job-321.sh`, `job-321.log`).
- Build 9ac6742, the same build as v3's accuracy and refinement runs (`commit.txt`).
- Mesh 90x114x135 from `results/o014h590/grid-590-g60.dat`, the 60x76x90 grid policy at $\mathrm{Re}_\tau$ 590. Started from v2's stage-1
  restart (`o014h590/s1`, `in.md5`).
- `case.Ubulk` 0.21907, `time.cfl` 1.0, 35 020 steps; statistics from step 3184 every 32 steps. np 5 (1x1x5) on P-cores 0–4.
- Compared with `compare.py --re-target 590` against the MKM 590 data (`compare.txt`, `errors.json`). σ from the window halves.

**Result:**

| q | ε v3 (mg) | σ (halves) | ε v2 (FFT, `o014h590` / scorecard v2 §2) | σ v2 | $\lvert\Delta\rvert/\sigma_\text{comb}$ | bar (absolute 395 bar) |
|---|---|---|---|---|---|---|
| $U^+$ | 0.0508 | 0.0004 | 0.0484 | 0.0003 | 4.4 | 0.1150 |
| $u'^+$ | 0.0977 | 0.0016 | 0.1031 | 0.0037 | 1.3 | 0.1888 |
| $v'^+$ | 0.0357 | 0.0026 | 0.0384 | 0.0039 | 0.6 | 0.1961 |
| $w'^+$ | 0.0539 | 0.0029 | 0.0531 | 0.0054 | 0.1 | 0.1447 |
| $-\overline{u'v'}^+$ | 0.0232 | 0.0020 | 0.0231 | 0.0037 | 0.0 | 0.0823 |

- $\mathrm{Re}_\tau$ 618.2 (v2 616.5; DNS 587.2). Window 24.9 eddy turnovers.
- Every quantity is far inside its bar, so the hold-out gate passes in the dry run. The largest margin used is $u'^+$: 0.1009 of 0.1888.
- Divergence at the end of each logged step, over 71 log lines: median $\max|\nabla\cdot U|$ $1.2\times10^{-3}\,U_b/\delta$ (largest $2.2\times10^{-3}$),
  median rms $4.4\times10^{-5}$. That is about 2× the 395 accuracy run's level, on a 1.5× finer mesh.
- 117.7 ms/step (max over ranks), 202 halo exchanges and no all-to-alls per step. The run was not timed for the scorecard.

**Caveats:**
- $U^+$ differs from v2 by $4.4\,\sigma_\text{comb}$ (0.0024 absolute) and $u'^+$ by 1.3. The halves-σ of $U^+$ here is 0.0003–0.0004, and it
  underestimates the run-to-run spread: two chaotically different pimpleFoam runs of one mesh differ by $2.1\,\sigma_\text{comb}$ in $U^+$
  (`a011-of-60x76x90-np6`). v3's 395 accuracy run is within $0.62\,\sigma_\text{comb}$ of v2 on every quantity
  (`a014-v3-acc-60x76x90-lab-12900k-2`), and the 395 refinement run differs in $U^+$ by 2.65 (`a014-v3-ref2-90x114x135-lab-12900k-2`).
  So this is not evidence of a solver difference. An ensemble would settle it; one run cannot.
- One run on one machine.
