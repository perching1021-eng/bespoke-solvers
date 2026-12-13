# A-049: division-free momentum stencils (`momentum.reciprocal`, opt-in). Timing PASSES the pre-registered bar; accuracy pending

**Question (pre-registered in task A-049, 16:03 UTC, before any run):** is `Channel::rhs` division-throughput-bound? It does 48 divisions per cell per
stage by row-invariant scalars (`/dx`, `/dz`, `/dy(j)`, `/h(j)`, `/h(j+1)`), kept as `vdivpd` (no `-ffast-math`). The opt-in key multiplies by reciprocals
computed once per row instead. Predicted: `momentum` −50 to −75 % (22 → 6–11 ns per cell per stage), step −18 to −26 % on C1 np 4.
Kill: `momentum` falls by < 25 %, or A-044's accuracy rule fires. Adopt as opt-in (orch's review): ≥ 25 % and the accuracy rule passes.

**Setup (check-m4/):**
- lab-4 (`aniruddh-lab-12900k-4`), queue job 407 (`407-X-a049-check-m4.sh`, `job-407.log`), 16:46–16:49 UTC, load 0.72 at start (the queue waits for < 1.0).
- Branch `aniruddh/A-049-reciprocal-rhs` 3ce2381 against main 733b842, both built with `-DCH395_WARNINGS_AS_ERRORS=ON`.
- C1 base 40×50×48, np 4 on P-cores 0–3, v7 keys (multigrid, 2 fixed V(2,1) cycles, mixed precision), CFL 1.0, from laminar.
- Timing: 1505 steps (5 warm-up), order def rcp rcp def × 3 (ABBA × 3), medians of `time_per_step_s` and of the `momentum` share.

**Results:**
- ctest 12/12 (including the new `m3-drcp-1`, `m3-drcp-4`, `m4-drcp-4` cases: decomposition-independent to 1.1e-15, divergence-free to 3.3e-16).
- Branch default vs main after 40 steps: `restart.bin` **bitwise identical**.

| key | ms/step median (n = 6, range) | `momentum` ms/step median (range) | `momentum` share | ns per cell per stage |
|---|---|---|---|---|
| false (default) | 4.611 (4.606–4.649) | 1.608 (1.598–1.620) | 0.348 | 22.3 |
| true | **3.585** (3.576–3.760) | **0.568** (0.560–0.602) | 0.159 | 7.9 |
| ratio | **0.7775 (step −22.3 %)** | **0.3534 (momentum −64.7 %)** | | |

The ranges do not overlap (the pre-registered condition for any claim).

**Predictions against results:**
| quantity | predicted | measured | |
|---|---|---|---|
| `momentum` | −50 to −75 % | **−64.7 %** | in range |
| ns per cell per stage | 6–11 | 7.9 | in range |
| step, C1 np 4 | −18 to −26 % | **−22.3 %** | in range |
| P(`momentum` ≥ 40 % lower) | 0.6 | yes | |
| default bitwise vs main | yes | yes | |
| recip vs default after 40 steps | rounding level, < 1e-12 relative | **6e-11 to 1.7e-10** relative (velocity), 1e-8 (pressure) | **missed**: see below |

- **Reading:** the kernel was division-bound. Removing the divisions took 14.4 ns of the 22.3 ns per cell per stage, against the 19.6 ns that 48 divisions at 2 cycles each would cost at 4.9 GHz. So about three quarters of the division time was exposed.
- **The difference after 40 steps is larger than predicted.** The pressure differs by about 1e-8 relative, which is the size of an FP32 rounding. The hypothesis, written before testing it: the mixed-precision multigrid (FP32 correction) turns 1-ulp FP64 differences into FP32 rounding flips. Job 412 (d1) tests it with `mg_precision=double` and the FFT solver. Result: (pending).
- **Not a claim:** this is a component timing on one machine. A speedup goes into the headline only through a CLAIMABLE scorecard, and making the key the default is Aniruddh's decision.

**Accuracy (pending):** jobs 408 (d1, run.noise 0.30), 409 (lab-2, 0.29), 410 (lab-4, 0.31): C1 base with the key on, v7 recipe, untimed, against the R1–R5 ensemble with A-044's rule (`eval_a049.py`).
