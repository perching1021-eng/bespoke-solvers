# Run: o005-null-test (O-005)

**Question:** does the evaluation pipeline give "about 1.0x and accuracy PASS" when OpenFOAM is scored against itself?

**Setup:** `bench/score.py --manifest manifest.json` (main's score.py and spec).
- Accuracy: the same run, `o007-of-consistent`, as both "ours" and "OF" (`compare.py --halves`, labelled twice).
- Perf: two **independent** pimpleFoam series at np 4. "ours" = the O-004 mpicount re-runs (3 repeats; `o004-mpi-profile`); "OF" =
  the T-018 perf records (`perf-of-*-aniruddh-laptop`). Same stock numerics, dt 0.2.
- No hold-out or configs: there are no OpenFOAM runs at 590.

**Result (card.txt):**
- **Cost normalisation: 1.03 / 1.02 / 1.00** at stock / x4 / x16. The harness, the dt normalisation and the pairing by machine and np
  are consistent to within run-to-run noise (≤ 3 %). The perf gate's FAILs are only "3 repeats" on the profile side, as expected.
- **Accuracy: FAIL on u′, v′, w′ and uv; PASS on U⁺ and Re_tau.**
  - The gate is $\varepsilon_q + 2\sigma_q \le \varepsilon_q^{OF} + 0.01$.
  - pimpleFoam's own $2\sigma_q$ is 0.019, 0.035, 0.032 and 0.022 for those four, all above the 0.01 slack.
  - So a code exactly as accurate and as noisy as OpenFOAM **cannot** pass.
  - This is not a harness bug. It is what ADR-0003/ADR-0007 specify: the gate means "better than OpenFOAM with statistical
    confidence", not parity.
  - Our solver passes because its $\sigma$ is 0.002–0.012 and its errors are well below OpenFOAM's (T-017).

**Conclusion:**
- The pipeline is sound: there is no normalisation or pairing bug.
- The accuracy gate is stricter than parity by $2\sigma - 0.01$ per quantity. Aniruddh chose the stricter gate (orch log,
  2026-12-11 16:55). Whether parity should pass is a human decision, raised with orch.
- Options:
  - keep (strict);
  - bar $= \varepsilon^{OF} + \max(0.01,\, 2\sigma^{OF})$ (parity passes; looser, so a spec change);
  - a longer OpenFOAM window to shrink $\sigma^{OF}$.
