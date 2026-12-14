# Run: a058-native-eval-m2 (A-058: is a -march=native OpenFOAM a faster tuned baseline?)

**Question.** Does OpenFOAM v2606 built with `-march=native -O3` (platform `linux64GccDPInt32OptNative`; on these i9-12900K desktops that is
alderlake, AVX2 + FMA) compute the same solution as the stock `Opt` build, and is it faster? The pre-registered rule for using it as a
sensitivity baseline: the sanity check passes, accuracy is equivalent, AND x16 np 4 native/Opt ≤ 0.97.

**Pre-registration.** `prereg-a058-native.md` (sent to orch at 21:34 UTC, before the build). Its rounding check failed in job 471
(record `a058-of-builds-checks-m2`), because its threshold was below the solver tolerances. `prereg-a058-native-amend1.md` (sent at
23:35 UTC, before this run) replaced only that check. Timing, accuracy and the decision rule are unchanged.

**Setup.** lab-2 (aniruddh-lab-12900k-2), job 475, 2026-12-13 23:36–00:05 UTC, nothing concurrent. Settings: tuned = hygiene + D* (2 1 2),
np 4. Harness defa82e; accuracy with main 52785b5's `run_accuracy.sh` (consistent IC, T_HALF 1500, as `o007-of-consistent`).
1. (1a) Opt vs Opt, the stock mesh, 20 steps, 17-digit fields. (1b) Opt vs OptNative with p / pFinal / U / UFinal tolerance 1e-12 and
   relTol 0.
2. Paired ABBA timing (Opt, native, native, Opt), with cool-down and idle before each block: x16 np 4 in blocks of 3, stock np 4 in
   blocks of 2. `out/t-*` hold the run_scaling records.
3. Accuracy with the native build. It is judged on the laptop by `judge_equiv.py` (main's compare.py), against `o007-of-consistent`'s
   profiles: |ε_q(native) − ε_q(stock)| ≤ 2√(σ_n² + σ_s²) for all 5 q, plus score.py's Re_τ rule and the minimum window.

**Result.**
- (1a) Opt vs Opt: **bitwise identical** (PASS). (1b) tight tolerances: max|dU|/max|U| **5.6e-13** ≤ 1e-8 (PASS); max iterations per solve
  40 (Opt) and 38 (native). The native build computes the same discrete solution. `out/rounding2.txt`.
- Timing (`out/timing.txt`):
  - x16 np 4: Opt 0.89526 s/step (6 runs, 0.89316–0.89842), native 0.89263 (0.89105–0.89421). **native/Opt = 0.9971.**
  - stock np 4: Opt 0.02670, native 0.02676. **native/Opt = 1.0023.**
- Accuracy (`judge/equiv.txt`): **EQUIVALENT**. Every |Δε| is within its bound (U+ −0.0042 vs 0.0048, urms+ +0.0040 vs 0.0314, vrms+
  +0.0061 vs 0.0407, wrms+ +0.0187 vs 0.0367, uv+ −0.0008 vs 0.0349). Re_τ 346.45 (stock 345.06), window 20.8 eddy turnovers.

**Verdict.** **Not adopted.** x16 np 4 native/Opt 0.9971 > 0.97. I predicted 0.98 with P(≤ 0.97) = 0.3, and the miss is on the slow
side. pimpleFoam gains nothing measurable from `-march=native` on this AVX2 + FMA machine (it is memory-bound at x16). The tuned-OpenFOAM
baseline and its cards stand. With SPDP's failed solve check (`a058-of-builds-checks-m2`), A-058 ends with no change to any baseline.
