# A-058 pre-registration: OpenFOAM built with -march=native (written 2026-12-13 21:34 UTC, before any evaluation run)

**Why.** Ours is built with `-march=native` by default (`CH395_NATIVE ON`). The OpenFOAM baseline uses the stock `Opt` build (`-O3`, no
`-march`). The external review asked for OF builds "only if lab time allows, separate installs" (ITEM 2 extension). All three lab machines
are i9-12900K: `-march=native` = `alderlake` = AVX2 + FMA (no AVX-512), confirmed in job 465's native-arch.txt.

**Build (job 465, lab-2, running).** A separate platform `linux64GccDPInt32OptNative` (rules `c++OptNative`/`cOptNative`: `-march=native
-O3`, as the tree's own `OptKNL`). The build passes iff Allwmake succeeds, the 8 tools the harness uses exist, and the md5 of the `Opt`
pimpleFoam / libfiniteVolume is unchanged. d1 and lab-4 each build for themselves later (CLAUDE.md rule 10), only if the gate below passes.

**Settings for every run here:** the selected tuned OpenFOAM = hygiene + D* (`OF_TIMING_HYGIENE=1`, decomposition (2 1 2) at np 4,
(1 1 2) at np 2), no fvSolution changes. Only the platform differs (`WM_COMPILE_OPTION=OptNative` vs `Opt`).

**(1) Rounding check (lab-2, cheap).** Stock mesh, np 4, the same IC and 20 steps with each build. Compare the final `U`.
- Expected: max|ΔU| / max|U| ≤ 1e-6 (FMA contraction changes rounding only; the turbulent trajectories separate later).
- If larger: STOP, no timing; report it as a finding (something other than rounding changed).

**(2) Accuracy (lab-2).** `run_accuracy.sh` with the native build, the same consistent IC and window as `o007-of-consistent` (T_HALF
1500, np 4). errors.json recomputed with main's compare.py (as `results/oftuned/judge.py`).
- Rule (equivalence, k = 2 as the spec): for all 5 quantities |ε_q(native) − ε_q(stock)| ≤ 2·√(σ_q(native)² + σ_q(stock)²), Re_τ by
  score.py's rule (|Re_τ − 395| ≤ |Re_τ(stock) − 395| + 0.01·395), and the window ≥ the spec's minimum.
- Not the ITEM 2 primary rule: stock itself fails that one (flagged before ITEM 2's results). A compile flag must be statistically
  indistinguishable from the Opt build, not better.

**(3) Paired timing screen (lab-2, nothing concurrent).** x16 np 4 (25 steps) and stock np 4 (420 steps), warmup 5, pinned, cool-down
≤ 50 C and load < 1 before each block. ABBA blocks (Opt, native, native, Opt; cancels a linear drift): blocks of 3 runs at x16 (6 + 6),
blocks of 2 at stock (4 + 4). Ratio = median(native) / median(Opt) per point. Each block records which pimpleFoam and libfiniteVolume it
loaded (`which`, `ldd`).

**Decision.**
- native is adopted for an ITEM 2 sensitivity series iff (1) and (2) pass AND x16 np 4 native/Opt ≤ 0.97.
- Then: native build on d1 and lab-4 (untimed, each machine for itself), the full 9-point series there, and cards
  `scorecard-v7-vs-tunedOF-native` and `scorecard-v8-candidate-d1-recip-vs-tunedOF-native` as a REPORTED variant. The selected tuned
  card (D*) is not replaced without orch's / Aniruddh's choice.
- If native/Opt > 0.97: reported as "no material gain", no series.

**Predictions.** OpenFOAM's hot loops (lduMatrix Amul / GAMG smoothers / fvc and fvm assembly) are indirectly addressed and
memory-bound at these sizes, so AVX2 + FMA helps little.
- x16 np 4 native/Opt 0.98 (range 0.94–1.01); P(≤ 0.97) = 0.3.
- stock np 4 (cache-resident, ~12 k cells per rank): 0.97 (range 0.92–1.00).
- Rounding check passes (P 0.95); accuracy equivalence passes (P 0.9).

**SPDP (single-precision linear solvers)** is a separate pre-registration if lab time allows. It is not covered here: its accuracy risk is
not rounding-level (pFinal tolerance 1e-6 sits near the FP32 floor).
