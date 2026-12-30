# GRI at 0.3 s against the 400x160 reference (O-022, O-027)

Same solver runs, rules, reference series and script as record `gri-0p2s`: frozen solver 08a2fbcc, our scored runs, nothing repeated. **Accuracy only, no timing.**

**All twelve entries pass at 0.3 s.** Asymmetry of the reference 3e-6 K (limit 1 K). u is inside its limit everywhere (closest: OH, 59 %); ours + u uses at most 25 % of the bar (OH); nothing grows on the finer mesh by more than u.

u = mesh (200x80 to 400x160) + what is left of the start (the two 400x160 runs at 0.2 s) + step on 200x80 at 0.3 s. Scored mesh 200x80.

| | left of the start | u | limit of u | ours | without reuse | ours + u | bar | OpenFOAM 100x40 | OpenFOAM 200x80 | ours, finer | old run, not used | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T | 8.8e-05 | 3.4e-04 | 2.5e-03 | 1.3e-04 | 1.4e-04 | 4.7e-04 | 1.0e-02 | 1.1e-02 | 7.7e-03 | 1.1e-04 | - | ok |
| Ux | 5.7e-05 | 2.8e-04 | 2.5e-03 | 2.5e-04 | 2.6e-04 | 5.3e-04 | 5.1e-03 | 5.1e-03 | 4.3e-03 | 1.5e-04 | - | ok |
| Uy | 8.1e-06 | 2.4e-04 | 7.6e-04 | 1.3e-04 | 1.4e-04 | 3.7e-04 | 1.5e-03 | 1.5e-03 | 1.1e-03 | 1.1e-04 | - | ok |
| CH4 | 3.9e-05 | 1.0e-04 | 6.3e-04 | 3.0e-05 | 3.0e-05 | 1.3e-04 | 1.3e-03 | 1.3e-03 | 2.1e-03 | 4.1e-05 | - | ok |
| O2 | 7.9e-05 | 3.2e-04 | 2.5e-03 | 1.2e-04 | 1.1e-04 | 4.4e-04 | 1.0e-02 | 1.3e-02 | 6.7e-03 | 9.5e-05 | - | ok |
| CO2 | 9.6e-05 | 4.0e-04 | 2.5e-03 | 1.7e-04 | 1.8e-04 | 5.6e-04 | 1.0e-02 | 1.3e-02 | 7.3e-03 | 1.4e-04 | - | ok |
| H2O | 8.4e-05 | 3.2e-04 | 2.5e-03 | 8.6e-05 | 8.6e-05 | 4.0e-04 | 1.0e-02 | 1.2e-02 | 6.9e-03 | 1.0e-04 | - | ok |
| CO | 1.6e-04 | 8.1e-04 | 2.5e-03 | 6.9e-04 | 5.3e-04 | 1.5e-03 | 1.0e-02 | 3.0e-02 | 2.4e-02 | 2.6e-04 | - | ok |
| OH | 2.3e-04 | 1.5e-03 | 2.5e-03 | 9.9e-04 | 9.8e-04 | 2.5e-03 | 1.0e-02 | 6.6e-02 | 4.4e-02 | 2.8e-04 | - | ok |
| heat | 1.9e-05 | 3.2e-04 | 2.5e-03 | 4.4e-04 | 5.0e-04 | 7.6e-04 | 7.2e-03 | 7.2e-03 | 6.6e-03 | 3.1e-05 | - | ok |
| peak_T | 1.9e-05 | 1.9e-04 | 1.3e-03 | 2.0e-04 | 1.8e-04 | 3.9e-04 | 5.0e-03 | 3.6e-02 | 2.2e-02 | 2.4e-05 | - | ok |
| flame_mm | 6.0e-04 | 1.1e-03 | 1.3e-02 | 9.2e-04 | 7.0e-04 | 2.0e-03 | 2.6e-02 | 2.6e-02 | 4.0e-02 | 4.8e-04 | - | ok |

- Species off by more than 1 % / 10 % of their range, of 52, not gated: ours 7 / 0, without reuse of chemistry 4 / 0, TDAC tutorial 50 / 13, on 200x80 47 / 7.
- NO, reported and not gated: ours 4.1e-03, u 4.6e-03, TDAC tutorial 1.7e-01.
- The snapshot was put together from the ranks' pieces while the reference went on to 0.5 s.
