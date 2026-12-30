# Stability test of maxCo 0.1 after the start, one reaction, 0.2 m/s (O-022)

**It passes.** ADR-0010, section 8: from the state at 0.1 s the hold-out's GRI reference may go on with maxCo 0.1. OpenFOAM only, nothing of our solver. Accuracy only, no timing. The test enters no `u`.

One reaction, 400x160, balanced build with tight linear solvers, from the same state at 0.1 s to 0.3 s: maxCo 0.1 (`one400-test-co01`) against 0.05 (`one400-cont-co005`). Limits set by orch on 30 December, 14:54 UTC, before the result was known.

| | limit | 0.2 s | 0.3 s |
|---|---|---|---|
| T, rms over range | 3e-3 | 6.4e-5 | 6.9e-5 |
| asymmetry of T [K] (partner) | 1 | 0.32 (0.26) | 0.33 (0.27) |
| largest velocities, change | 5 % | 0.02 % | 0.02 % |

Largest |Ux| 0.291 and |Uy| 0.720 m/s in both.

**Why the test was needed.** At the start 0.1 is unstable at this inlet speed: with the chemistry off, false velocities grow from about 7.5 ms on (1.42 m/s at 10 ms instead of 0.27). In the settled flame this does not happen within 0.2 s.
**What it does not show:** GRI was not tested. The GRI runs are checked by the same limits for asymmetry and velocities at every gated time; if one fails after 0.1 s, the run goes back to 0.1 s and on with 0.05.

Script: `raw/stab.sh`. The fields stay on the machine.
