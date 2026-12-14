---
id: A-058
title: Tuned OpenFOAM builds (external review ITEM 2 extension): -march=native and SPDP installs (separate), accuracy + paired timing
status: done
owner: aniruddh
phase: 1f
module: cases/channel395/openfoam
depends: []
created: 2026-12-13 by aniruddh
updated: 2026-12-14
---

External review ITEM 2 extension (orch, 2026-12-13: "only if lab time allows, separate installs; otherwise make them tasks"): tuned-OpenFOAM builds as the fairer baseline.

1. openfoam.com v2606 built with `-march=native` (WM_COMPILE_OPTION Opt, plus a `c++ARCH` override), in a separate install under `results/deps/`. It must not touch the stock install the cards use.
2. The SPDP build (WM_PRECISION_OPTION=SPDP: single-precision fields, double-precision solve).

For each: the same accuracy gate as ITEM 2's tuned configs (run_accuracy.sh, np 4, T_HALF 1500), then x16 np 4 timing paired against the stock build in-session. Pre-register the expected change first: the review cites literature for SPDP and a few % for -march=native on OpenFOAM's memory-bound kernels.

A card vs the tuned build only if it passes the accuracy gate. A build takes about 1-2 h per machine, so it needs a lab slot with nothing timed running.

## Notes log
- 2026-12-13 20:51 UTC aniruddh: created
- 2026-12-13 21:30 UTC aniruddh: claimed
- 2026-12-13 21:30 UTC aniruddh: lab-2 job 465 (started ~21:33 UTC): -march=native build as separate platform linux64GccDPInt32OptNative (rules c++OptNative/cOptNative like OptKNL); output results/of-native-build-m2 on lab-2; Opt platform md5-checked unchanged. Evaluation (accuracy + paired timing) to be pre-registered before any run.
- 2026-12-13 21:37 UTC aniruddh: pre-registration results/of-native/prereg-a058-native.md sent to orch 21:36 UTC; evaluation = lab-2 job 466 (queued behind build 465): rounding check, ABBA paired timing x16/stock np 4, run_accuracy native; output results/of-native-eval-m2 on lab-2
- 2026-12-13 21:40 UTC aniruddh: SPDP pre-registration results/of-native/prereg-a058-spdp.md sent to orch 21:41 UTC (v2606 SPDP = FP32 scalar + FP64 solveScalar); build = lab-2 job 467 after 466, output results/of-spdp-build-m2
- 2026-12-13 22:08 UTC aniruddh: 22:08 UTC: SPDP evaluation job 469 queued on lab-2 after the SPDP build 467 (results/of-native/jobs/469-X-of-spdp-eval-m2.sh, out results/of-spdp-eval-m2). Implements prereg-a058-spdp.md: (1) solve check (stock np 4, 20 steps, DP vs SPDP, both D* + hygiene; maxIter read from the OpenFOAM source, default 1000), then (3) ABBA timing, then (2) accuracy (T_HALF 1500). Reading of 'the continuity errors': BOTH the max over all correctors and the max after the final corrector must be <= 10x DP's (the stricter reading; parser tested on synthetic pass and fail logs). Order (1),(3),(2) as the native job; no rule changes.
- 2026-12-13 22:12 UTC aniruddh: 22:13 UTC: build gap found and fixed in the plan, no result affected. lab-2's OpenFOAM tree has no applications/ (copied from d1 without it; src identical: api-info, src Make/files, Allwmake, etc/bashrc md5 equal). So 465 built the OptNative src libraries only (0 errors; applications/Allwmake not found; no pimpleFoam), and 466 stopped at its first check ('native pimpleFoam missing: STOP', before any run). 467 (SPDP src build, untimed) runs now on idle lab-2. When d1's ITEM 2 series end (~23:05) applications/ (33 MB) is copied d1 -> lab-2 with a manifest md5 on both sides (not before: nothing concurrent with d1's timing). Then held jobs are released: 470 (top-level Allwmake for OptNative and SPDP: applications + modules; binaries checked; DP Opt md5 unchanged) -> 471 (= 466 unchanged) -> 472 (= SPDP eval 469 unchanged).
- 2026-12-13 22:53 UTC aniruddh: 22:55 UTC: 467 SPDP src build done (22:46; 104 libraries, 0 errors; applications missing as expected; DP Opt md5 unchanged). Precision verified on the binary: libfiniteVolume exports Field<float> 5226 / Field<double> 84 symbols in SPDP vs 0 / 5232 in DP (scalar = float, solveScalar = double). Waiting for d1 idle (~23:05) to copy applications/, then 470 -> 471 -> 472.
- 2026-12-13 23:05 UTC aniruddh: 23:05 UTC: d1 idle after the ITEM 2 series, so job 473 (untimed, speculative) builds SPDP then OptNative platforms on d1 (d1's tree has applications/; OptNative rules as 465's; DP Opt md5-checked). Used only if 471/472 pass the pre-registered rule (then a sensitivity series needs d1 + lab-4 builds; lab-4 also needs applications/ copied, after its timing job 468).
- 2026-12-13 23:17 UTC aniruddh: 23:17 UTC: lab-4 free after 468: applications/ copied d1 -> lab-4 (manifest md5 equal; src md5 equal to d1/lab-2); job 474 (untimed, speculative) builds SPDP + OptNative on lab-4, like 473 on d1. Both only used if 471 / 472 pass the pre-registered rule.
- 2026-12-13 23:31 UTC aniruddh: 23:31 UTC: 470 done: OptNative and SPDP platforms complete on lab-2 (282 binaries, 151 libraries each = DP Opt's; Allwmake rc 0, 0 errors; DP Opt md5 unchanged). 471 (native eval) next, then 472 (SPDP eval).
- 2026-12-13 23:36 UTC aniruddh: 23:36 UTC: native rounding check FAILED as pre-registered (471: 1.317e-5 > 1e-6; logged). Amendment 1 (prereg-a058-native-amend1.md, sent to orch 23:35 before any run): (1a) Opt-vs-Opt bitwise control, (1b) both builds with p/pFinal/U/UFinal tol 1e-12 relTol 0, PASS iff <= 1e-8; then the original timing + accuracy unchanged. Job 475 queued on lab-2 after 472 (out results/of-native-eval2-m2).
- 2026-12-13 23:37 UTC aniruddh: 23:37 UTC: SPDP solve check FAILED (472): continuity after the final corrector 10.99x DP (limit 10, the both-maxima reading fixed 22:08 before the run); all-corrector max 1.01x; no maxIter; pFinal converged. STOP as pre-registered; finding, not loosened. Native: 475 (amendment 1) queued/running on lab-2.
- 2026-12-13 23:38 UTC aniruddh: 23:38 UTC: amendment 1 PASSED (job 475): (1a) Opt vs Opt bitwise identical (control OK); (1b) tight tolerances (1e-12, relTol 0) Opt vs OptNative max|dU|/max|U| 5.6e-13 <= 1e-8 (max iterations 40 / 38). The native build computes the same discrete solution; 471's 1.3e-5 was the solver path. Timing (2) started 23:37, accuracy (3) after; out results/of-native-eval2-m2.
- 2026-12-13 23:55 UTC aniruddh: 23:55 UTC: native timing (475): x16 np 4 native/Opt 0.9971, stock np 4 1.0023 -> NOT adopted by the pre-registered rule (<= 0.97). SPDP failed its solve check. A-058's outcome: neither build changes the tuned-OpenFOAM baseline. Accuracy run finishing for the record; then register a058-native-eval-m2 and close A-058 (review: findings only, no code).
- 2026-12-14 00:06 UTC aniruddh: claimed -> review -- Findings only, no code. Records a058-of-builds-checks-m2 (both builds; SPDP solve check FAILED 10.99x continuity; native rounding check FAILED as mis-set) and a058-native-eval-m2 (amendment 1 PASSED: bitwise control, 5.6e-13 at tight tolerances; x16 np 4 native/Opt 0.9971, stock 1.0023; accuracy equivalent) -> neither build adopted; the tuned-OF baseline stands. orch: please close.
- 2026-12-14 00:07 UTC aniruddh: 00:07 UTC: speculative builds 473 (d1) / 474 (lab-4) stopped (TERM to the job tree only; rc 143; queue runners untouched): neither build is adopted. Their SPDP platforms had completed; the OptNative ones are partial (results/OpenFOAM/.../platforms/linux64GccDPInt32OptNative on d1 and lab-4: unused, may be deleted). DP Opt platforms untouched. All three labs idle.
- 2026-12-14 05:09 UTC orch: review -> done -- orch sign-off sweep 14 Dec: all PRs merged; outcome recorded
