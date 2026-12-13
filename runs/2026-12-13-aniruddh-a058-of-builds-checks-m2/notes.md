# Run: a058-of-builds-checks-m2 (A-058: -march=native and SPDP OpenFOAM builds on lab-2, and their pre-registered sanity checks)

**Question.** Do OpenFOAM v2606 builds with `-march=native` (platform `linux64GccDPInt32OptNative`) and with `WM_PRECISION_OPTION=SPDP`
(`linux64GccSPDPInt32Opt`: scalar = float, solveScalar = double) pass the sanity checks pre-registered before any build or run? Those checks
gate the paired timing and the accuracy runs (`prereg-a058-native.md`, `prereg-a058-spdp.md`, both sent to orch on 2026-12-13 at
21:34 and 21:40 UTC).

**Setup.** lab-2 (aniruddh-lab-12900k-2), queue jobs 465, 467, 470, 471 and 472; scripts and logs are in `jobs/`.
- Builds (untimed): the native and SPDP src libraries (465, 467). lab-2's tree had no `applications/`, so those two builds stopped before
  the applications. `applications/` was copied from d1's tree (identical source; manifest md5 equal on both sides), then job 470 ran the
  top-level Allwmake for both platforms.
  - Each platform has 282 binaries and 151 libraries (= DP Opt), Allwmake rc 0 and 0 errors (`builds/build-summaries.txt`).
  - The DP Opt platform the cards use is md5-checked unchanged.
  - The SPDP binary was checked to be FP32: libfiniteVolume exports `Field<float>` 5226 / `Field<double>` 84 symbols, against 0 / 5232 in DP.
- Settings for every check: tuned OpenFOAM = hygiene + D* (2 1 2), np 4, stock mesh, 20 steps, the same tutorial IC; only the platform
  differs. Harness defa82e.

**Result.**
- **Native, rounding check (job 471): FAIL.** At time 4 (20 steps), max|dU| 2.538e-6, max|U| 0.1927, ratio **1.317e-5** against a rule of
  ≤ 1e-6. The job stopped (no timing, no accuracy), as pre-registered. `native-eval/rounding.txt`.
  - Diagnosis, from the 17-digit logs `native-eval/rnd-*.log`: step 1's first p solve (GAMG, relTol 0.1) starts from initial residuals
    equal to 3e-15 relative. It ends with final residuals 1.1e-3 apart (0.0042646 vs 0.0042598), with the same iteration counts. So the
    GAMG path differs, and a solve converged only to 10 % carries that difference at solver-tolerance size.
  - The 1e-6 threshold was below the solver tolerances (U 1e-5). That was an error in the pre-registration. Amendment 1
    (`prereg-a058-native-amend1.md`, sent to orch at 23:35 UTC before any new run) replaces it with an Opt-vs-Opt control and a
    tight-tolerance comparison (job 475, its own record).
- **SPDP, solve check (job 472): FAIL.** `spdp-eval/solvecheck.txt`.
  - No solve hit maxIter (1000, read from the source). Iteration counts match DP, and pFinal converges (final residual max 8.75e-7).
  - Continuity, sum local: the max over all correctors is SPDP / DP = 1.01. The max after the final corrector is 1.345e-8 vs 1.224e-9 =
    **10.99×**, against a limit of 10×.
  - The reading "both maxima ≤ 10×" was fixed before the run (A-058 note at 22:08 UTC). It fails and is not loosened.
  - Likely mechanism: FP32 face fluxes put a floor of about 1e-8 on the continuity error.
  - The job stopped (no timing, no accuracy).

**Verdict.** Both pre-registered sanity checks FAILED. SPDP is reported as a finding: OpenFOAM's mixed-precision mode raises the
post-solve continuity error about 11× on this case, and it is not timed. The native build goes on under amendment 1 (a corrected check
method, disclosed). No card, default or headline changes.
