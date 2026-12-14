# a057-item1-check-m4: A-057 item 1 as first built (29b0d365): checks and timing, lab-4 job 476

**Pre-registration:** `prereg-item1.md`, sent to orch 2026-12-14 03:38 UTC, before the job.

**Commits:** branch `aniruddh/A-057-fused-dead-r` 29b0d365 vs main e3eb59a8.

**Script:** `476-X-a057-check-m4.sh`. Log: `job476.log`.

## Checks
- Build with `-Werror` (branch and main): OK.
- ctest 12/12 pass.
- **Bitwise:** restart.bin after 40 steps from laminar, v7 keys.
  - **Fused path: 0 of 36 pairs IDENTICAL.** Matrix: stock / x4 / x16 × np 1, 2, 4 × fu, bfu, tffu, vtffu.
  - **x16 np 4 default (unfused) path: DIFFERS.** The source of this path did not change.
  - The differences are values, not signed zeros (`cmpbin.py`): stock np 1 fu max |du| 1.46e-11; tffu 1.39e-9.
  - The registration said "a difference could only come from a signed zero". That was wrong: it covered the arithmetic, not the codegen.
- Diagnosis, record `a057-item1-diag-m2` (lab-2 job 477):
  - with `-ffp-contract=off`, branch vs main is IDENTICAL;
  - the extra `rhsT` instantiations (one sweep per read/store combination) changed GCC's inlining and FMA contraction, including in the
    unfused `rhsT`.

**Verdict by the registered rule: NOT ADOPTED (not bitwise).**

## Timing
ABBA × 3 at np 4 on P-cores 0–3, both reciprocal keys. x16 240×50×192 (run.dims auto + node α/β, 300 steps), C1 40×50×48 (1505 steps).

| size | arm | ms/step median (n = 6, range) | momentum ms | poisson ms |
|---|---|---|---|---|
| x16 | bF (main) | 102.742 (102.489–102.813) | 28.877 | 61.349 |
| x16 | bF1 (item 1) | 103.597 (103.100–103.797) | 29.759 | 61.295 |
| x16 | tF (main) | 97.221 (96.896–97.450) | 23.315 | 61.404 |
| x16 | tF1 (item 1) | 107.989 (107.792–108.422) | 33.815 | 61.632 |
| C1 | bF / bF1 | 3.726 / 3.982 | 0.622 / 0.867 | 2.632 / 2.631 |
| C1 | tF / tF1 | 3.698 / 4.490 | 0.594 / 1.388 | 2.627 / 2.626 |

- x16 step: **bF1/bF 1.0083** and **tF1/tF 1.1108** (ranges separate); momentum 1.031 / 1.450. Predicted 0.980 / 0.989.
- C1 step: bF1/bF 1.069, tF1/tF 1.214 (ranges separate); momentum 1.395 / 2.339.
- Item 1 as built is **slower**, worst with FP32 tendencies and in cache. Poisson is unchanged.
- The slowdown is the `rhsT` codegen change (outlined helpers, other FMAs; `a057-item1-diag-m2`), not the saved traffic. Not adopted on
  both counts (not bitwise, and slower).

**Confound:** the branch's fused `rhsT` code differs from main's. It has different inlining and FMAs; some helpers are outlined. So bF1/bF
and tF1/tF measure item 1 *plus* that codegen change, not the saved traffic alone. Item 1b (daef6f90; `a057b-check-m2`, `a057b-time-m4`)
keeps main's `rhsT` instantiations. It is the clean measurement.
