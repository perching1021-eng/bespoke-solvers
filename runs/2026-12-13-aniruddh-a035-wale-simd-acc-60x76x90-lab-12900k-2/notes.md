# Run: a035-wale-simd-acc-60x76x90-lab-12900k-2 (A-035: WALE omp simd as a rounding-level change)

**Question:** A-034 (WALE by rows under `omp simd`, `-fno-math-errno`) is not bitwise identical: FMA contraction differs between the vector
and scalar loops (`a034-wale-simd-lab-12900k-4`; lab-2 job 345 showed the two paths identical under `-ffp-contract=off`). Does it pass
ADR-0003's accuracy gate (B.1) on v4's acc recipe, and is it consistent with v4's own acc run? Criteria were pre-registered in A-035
(05:47 UTC) before the run.

**Setup:** v4's acc recipe exactly (job 341): 60x76x90, np 3 on P-cores 5–7 of lab-2, `run.dims=1,3`, from the o016 restart, 18 923 steps,
statistics from step 1183 every 12, `time.cfl 1.0`, `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`,
`mg_precision=mixed`. Build: A-034's branch 0dbf183 (Release, `-march=native`), `sgs.wale_simd=true` (log: "WALE: rows, omp simd").
Job `346-X-a035-acc-m2.sh`. Compared with `compare.py --halves` against MKM 395, OF = `o007-of-consistent`.

**Result** (ε ± σ from the halves):

| q | A-035 run | ε + 2σ | bar | B.1 | v4 acc (`a025-v4-acc-60x76x90-lab-12900k-2`) | Δε | $\lvert\Delta\varepsilon\rvert/\sigma_\text{comb}$ |
|---|---|---|---|---|---|---|---|
| $U^+$ | 0.0494±0.0013 | 0.0520 | 0.1150 | pass | 0.0479±0.0018 | +0.0015 | 0.70 |
| $u'^+$ | 0.0923±0.0051 | 0.1026 | 0.1888 | pass | 0.0842±0.0064 | +0.0082 | 1.00 |
| $v'^+$ | 0.0433±0.0052 | 0.0537 | 0.1961 | pass | 0.0436±0.0026 | −0.0003 | 0.05 |
| $w'^+$ | 0.0533±0.0072 | 0.0676 | 0.1447 | pass | 0.0587±0.0063 | −0.0054 | 0.56 |
| $-\overline{u'v'}^+$ | 0.0148±0.0018 | 0.0184 | 0.0823 | pass | 0.0151±0.0054 | −0.0003 | 0.06 |

$\mathrm{Re}_\tau$ 399.68 (rel. error 0.0118 against 395; bar 0.1364). Window 24.3 eddy turnovers (≥ 15). The trajectories diverge as
expected for a rounding-level change (t = 5287.27 at step 30 923 here, 5352.32 in v4's run: a different adaptive-Δt history).

**Verdict: adopted.** Both pre-registered criteria hold: B.1 passes on every quantity, and the largest $\lvert\Delta\varepsilon\rvert/\sigma_\text{comb}$
is 1.00 ($u'^+$) against the limit 2. A-034 goes to a PR as a rounding-level change (not bitwise). It stays out of v6 (bitwise, gates
reused) and enters the next scorecard after v6, which reruns all gates.
