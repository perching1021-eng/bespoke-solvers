# A-044 probe P-1: CFL 1.2 / 1.4 on C1 against the 5-realisation CFL-1.0 ensemble. **Both KILLED** (pre-registered rule)
C1 base 40×50×48, v7 recipe, main a674e2a; run.noise 0.30 (d1, job 394), 0.29 (lab-2, 395), 0.31 (lab-4, 396). Untimed. Reference: R1–R5 base (face, own u_τ).
Rule: kill if any of U+, u'+, v'+, w'+, uv+, Re_τ has |mean shift| > 2√(s²/3 + s²/5) (s = sd of the 5 CFL-1.0 values), or B.1 fails.

| q | CFL 1.0 (n=5) | CFL 1.2 shift / tol | CFL 1.4 shift / tol |
|---|---|---|---|
| U+ | 0.0532 | **−0.0037 / 0.0033 KILL** | **−0.0073 / 0.0033 KILL** |
| u'+ | 0.0582 | −0.0022 / 0.0037 | +0.0004 / 0.0037 |
| v'+ | 0.0726 | +0.0025 / 0.0081 | **+0.0098 / 0.0081 KILL** |
| w'+ | 0.0802 | +0.0019 / 0.0111 | +0.0072 / 0.0111 |
| uv+ | 0.0218 | −0.0007 / 0.0013 | **−0.0016 / 0.0013 KILL** |
| Re_τ | 400.77 | **−1.51 / 1.50 KILL** | **−3.07 / 1.50 KILL** |

- B.1 passes in all six runs. Mean Δt 0.343 (CFL 1.2) and 0.405 (CFL 1.4), against 0.284.
- The shifts grow with CFL (Re_τ 400.8 → 399.3 → 397.7), so they are a systematic time-step error, as A-007 found on the stock mesh (−2 at 1.2). CFL 1.2 fails by a small margin, but the rule is the rule.
- Config diff vs R2 (checked): time.cfl, run.noise, run.init, io.grid path, steps, and new keys at their bitwise defaults.
- **Conclusion: Δt stays at CFL 1.0. The time step is accuracy-limited on the v7 mesh too.** That makes the mean-advection shift (which targets the advection error) the remaining Δt lever.
