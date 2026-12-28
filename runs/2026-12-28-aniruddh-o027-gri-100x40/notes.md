# O-027: GRI in our solver on 100x40; rate reuse and chemistry sharing (accuracy and work counts only)

Commit 8766389c (reuse runs: its parent with the same numerics). host6, shared and busy: **wall times mean nothing and are not compared**. Settings of `config/one-reaction.ini` + `config/gri.ini`
unless noted. Differences: rms over cells / range. All fields, times and maxima are in `raw/summary.md`.

| Largest difference over all compared fields | 0.05 s | 0.1 s | 0.2 s | 0.5 s |
|---|---|---|---|---|
| one reaction, `keep_rate` 1 against 0 | 1e-13 | 2e-14 | 4e-10 | 3e-7 |
| GRI, `keep_rate` 1 against 0 (with CO, OH, NO) | 3e-7 | 7e-8 | 5e-7 | 5e-6 |
| GRI, balancing on against off | 0 | 0 | 0 | 0 |

- **Reuse:** 51 % of the cell steps are integrated with one reaction, 40 % with GRI.
- **Balancing (GRI, 4 x 1 ranks):** kernel time of the slowest rank over the mean falls from 2.53 to 1.04. The two runs give the same fields to all digits written.
- **Our own error in time and chemistry** (GRI, against steps and tolerances cut by 2 and 10, no reuse), T: 7.7e-4 at 0.02 s, 4.0e-4 at 0.05 s, 2.0e-4 at 0.1 s. H2O at 0.02 s is the worst gated major field, 3.4e-3.
- **Settled flame:** peak T 1952.02 K, heat release 2139.22 W/m.
- **Mass error**, largest printed: 0.43 % (0.25 % with half the step), both at the start. The ADR-0010 draft allows 0.2 % on the scored mesh.
- Not shown here: agreement with OpenFOAM. That needs O-022's balanced GRI reference with small steps.
