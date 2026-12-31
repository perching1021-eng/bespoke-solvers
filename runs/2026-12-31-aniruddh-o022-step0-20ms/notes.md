# O-022: step 0 of the hold-out to 20 ms: maxCo 0.05 does not pass the rule

- **Purpose:** the largest time step at which OpenFOAM is stable at 0.2 m/s on 400x160, chosen with the chemistry off, before the GRI hold-out reference is made. Rule: asymmetry of T below 1 K, mean T within 1 %, T within 3e-3 (rms over range) of the run with half the step; largest velocities within 5 %.
- **Runs:** OpenFOAM v2606, balanced build, tight linear solvers, GRI species without reactions, both inlets 0.2 m/s, 400x160, `deltaT` 1e-6. Continued from 10 to 20 ms with maxCo 0.05 and 0.025. 8 ranks on host6, other jobs beside. **No timing.**
- **Result: 0.05 passed at 10 ms and fails at 20 ms.** T differs by 4.0e-2 (limit 3e-3) and the largest $U_y$ by 10 % (limit 5 %). Asymmetry (0.02 K) and mean T (0.28 %) pass.

| t | T, 0.05 against 0.025 | of it in the 2 rows (of 40) next to each outlet | largest Uy, 0.05 and 0.025 [m/s] | asymmetry [K] |
|---|---|---|---|---|
| 10 ms | 2.1e-3 | 1.2e-3 | 0.283, 0.281 | 0.003, 0.19 |
| 15 ms | 4.6e-2 | 4.2e-2 | 0.274, 0.322 | 0.59, 0.05 |
| 20 ms | 4.2e-2 | 2.0e-2 | 0.357, 0.395 | 0.01, 0.02 |

(T here on 100x40, over all rows. The rule leaves out the 4 mm, 8 rows, next to each outlet and still finds 4.0e-2 at 20 ms: by then the difference has spread through the whole domain, 2.9e-2 of the 4.2e-2 are in the middle 20 rows.)

- **It does not look like the instability seen with 0.1 and 0.2.** Those had false velocities of 1.2 to 1.4 m/s at 10 ms; here the largest is 0.4 m/s in both runs.
- **Likely cause: the outlets.** With one reaction at 0.2 m/s they switch between outflow and inflow several times from 10 to 16 ms, at times that change with the steps (record `2026-12-30-aniruddh-holdout-one-reaction-08a2fbcc`, correction). The difference here is largest at the outlets first (15 ms) and in the middle later (20 ms). This is not proven: these runs have no flux output, and at the three snapshots there is almost no inflow.
- If this is the cause, no step will pass a comparison at 15 to 20 ms, and the rule at 20 ms does not measure stability.

What to do is with orch. No reference run of the GRI hold-out exists yet.
