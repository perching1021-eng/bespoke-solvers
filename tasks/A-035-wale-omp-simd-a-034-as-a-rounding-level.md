---
id: A-035
title: WALE omp simd (A-034) as a rounding-level change: ADR-0003 accuracy gate (v4 acc recipe) and consistency with v4's acc run
status: done
owner: aniruddh
phase: pp1d
module: solvers/channel395/src/case
depends: [A-034]
created: 2026-12-13 by aniruddh
updated: 2026-12-13
---

**Context:** A-034 (WALE by rows under `omp simd`, `channel_sgs.cpp` with `-fno-math-errno`) is fast but not bitwise identical, so it was
rejected by its pre-registered bitwise rule (`a034-wale-simd-lab-12900k-4`):
- `sgs` ×0.375;
- step 0.962 at x16 np 4, 0.933 at x16 np 1, 0.962 at x4 np 4, 0.964 at stock np 4.

The cause is established. Built with `-ffp-contract=off`, the two paths are IDENTICAL (lab-2 job 345). Under GCC's C++ default (`fast`),
the vector loop fuses different multiply-adds than the scalar loop, so the difference is rounding: 12 steps from laminar give ≤ 3.6e-16
absolute in $u, v, w$. A change at that level cannot be checked bitwise. It is checked as any numerics change is, against ADR-0003's
accuracy gate. This task does that.

**The change under test:** A-034's branch, 0dbf183, with `sgs.wale_simd=true` (default). Against v4's gate build (a43b709), every other
`solvers/` difference on this configuration is bitwise identical: A-026 and A-030 by their records, and A-028 changes only the grid
choice, with the grid fixed here. So A-034 is the only non-bitwise difference.

**Run (pre-registered, before it runs):** v4's acc recipe exactly (job 341):
- 60x76x90, np 3 on P-cores 5–7 of lab-2, `run.dims=1,3`;
- from the o016 restart, 18 923 steps, statistics from step 1183 every 12, `time.cfl 1.0`;
- `poisson.solver=mg`, `mg_guess=zero`, `mg_tol=0`, `mg_max_cycles=2`, `mg_precision=mixed`.

Then `compare.py` against MKM 395, with OF = `o007-of-consistent`, as `a025-v4-acc-60x76x90-lab-12900k-2`.

**Adopted iff both hold:**
1. **Spec accuracy gate (B.1),** unchanged: $\varepsilon_q + 2\sigma_q \le \varepsilon_q^{OF} + 0.01$ for $U^+$, $u'^+$, $v'^+$, $w'^+$ and
   $-\overline{u'v'}^+$; $\mathrm{Re}_\tau$ within its 1 % slack; window ≥ 15 eddy turnovers.
2. **Consistency with v4's acc run:** $\lvert\varepsilon_q - \varepsilon_q^{v4}\rvert / \sigma_\text{comb} \le 2$ for every $q$. That is the
   same test v4 passed against v3, and the size of run-to-run trajectory differences (the A-024 spread test).

If either fails, A-034 stays out and the card records why.

**If adopted:**
- PR from A-034's branch, merged with main, with the PR stating it is rounding-level and not bitwise.
- The A-034 `restart_test.sh` block changes from "bitwise" to "the key takes effect, plus a tolerance check". It must not claim
  bitwise.
- A-034 is not in v6, which stays bitwise with its gates reused. It goes into the next scorecard after v6, which reruns all gates.

## Notes log
- 2026-12-13 05:47 UTC aniruddh: created
- 2026-12-13 05:48 UTC aniruddh: claimed
- 2026-12-13 06:01 UTC aniruddh: claimed -> done -- Adopted: a035-wale-simd-acc-60x76x90-lab-12900k-2: B.1 passes all q (w'+ 0.0676 vs bar 0.1447), max |d eps|/sigma_comb 1.00 (u'+) vs v4 acc (limit 2). A-034 -> PR #109 as rounding-level
- 2026-12-13 06:15 UTC orch: done -> done -- accuracy gate for A-034 passed (orch verified message; record a035-wale-simd-acc-60x76x90-lab-12900k-2)
