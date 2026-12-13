# A-058 pre-registration, part 2: OpenFOAM built with WM_PRECISION_OPTION=SPDP (written 2026-12-13 21:40 UTC, before any build or run)

**What SPDP is in this tree** (openfoam.com v2606, `src/OpenFOAM/primitives/Scalar/scalar/scalarFwd.H`): `scalar` = float and
`solveScalar` = double. Every field, flux and matrix coefficient is stored in FP32. The linear solvers' working vectors (psi, source,
residual) are FP64. It is NOT "FP32 linear solve, FP64 fields". The bytes of nearly every array halve, and so does the precision of the
stored state.

**Build (lab-2 job 467, after the native evaluation 466).** A separate platform `linux64GccSPDPInt32Opt` (`WM_PRECISION_OPTION=SPDP`,
the stock `Opt` flags, NOT native, so the two effects stay separate). The build passes iff Allwmake succeeds, the 8 tools the harness
uses exist, and the md5 of the DP `Opt` pimpleFoam / libfiniteVolume is unchanged.

**Settings for every evaluation run:** tuned = hygiene + D* (2 1 2) at np 4, no fvSolution edits; only the platform differs.

**(1) Solve check (lab-2, cheap).** Stock mesh np 4, 20 steps, from the same IC as the DP run.
- Pass iff no p / pFinal / U solve stops at maxIter, and the continuity errors (sum local) are within 10× of the DP run's.
- Fail → STOP (no timing): "SPDP cannot reach the stock tolerances". Changing tolerances would be another config (ITEM 2 C4-like),
  which needs its own accuracy run.

**(2) Accuracy (lab-2).** `run_accuracy.sh` with the SPDP build: consistent IC, T_HALF 1500, np 4, as `o007-of-consistent`.
- The same equivalence rule as the native build: for all 5 quantities |ε_q(SPDP) − ε_q(stock)| ≤ 2·√(σ_q(SPDP)² + σ_q(stock)²).
- Plus score.py's Re_τ rule, and the window ≥ the spec's minimum.

**(3) Paired timing screen (lab-2, nothing concurrent).** The same design as the native screen. x16 np 4 and stock np 4; ABBA blocks
(DP Opt, SPDP, SPDP, DP Opt): blocks of 3 at x16, blocks of 2 at stock. Cool-down and idle before each block.

**Decision.**
- SPDP gets a REPORTED sensitivity series iff (1) and (2) pass AND x16 np 4 SPDP/DP ≤ 0.97. The series: SPDP builds on d1 and lab-4,
  the full 9 points, cards `scorecard-v7-vs-tunedOF-spdp` and `scorecard-v8-candidate-d1-recip-vs-tunedOF-spdp`.
- Otherwise it is reported as a finding, with no series.
- It never replaces the selected tuned card without orch's / Aniruddh's choice.
- Ours is FP64 state on the cards (its opt-in FP32 keys are off there). A card against FP32-state OpenFOAM is labelled as such.

**Predictions.**
- pimpleFoam at x16 np 4 is memory-bound, and halving the bytes of fields and matrices gives SPDP/DP 0.75 (range 0.60–0.95);
  P(≤ 0.97) = 0.8. Stock np 4 (more cache-resident): 0.85 (0.70–1.00).
- Solve check passes with P 0.8: pFinal's 1e-6 absolute tolerance on FP32 coefficients with FP64 residual accumulation should be
  reachable, but the normalisation is in FP32.
- Accuracy equivalence passes with P 0.6: 22,500 steps of FP32 state may lose the small near-wall increments of U (relative
  precision 6e-8 against dt·accel).

_Added 21:41 UTC, after sending to orch; rules and predictions unchanged:_ the closest prior work is Brogi et al., "On floating point
precision in computational fluid dynamics using OpenFOAM" (arXiv:2209.06105; `claimed`). It confirms that the mode (v1906+) keeps most of
the code in single precision and the linear algebra in double. It finds single precision sufficient for most laminar flows, but not always
for turbulent ones, where reduced precision can hurt the linear solvers. That supports the 0.6 accuracy prior. No LES channel result
was found.
