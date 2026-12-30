# GRI at 0.2 s against the 400x160 reference (O-022, O-027)

Solver 08a2fbcc (frozen), the scored runs of record `scored-accuracy-08a2fbcc`; nothing was run again on our side. Rules: ADR-0010 (draft, #226) at 164c0106. Reference and its second run: OpenFOAM v2606, balanced build, tight linear solvers, `linear` scheme, host6. **Accuracy only, no timing.**

**All twelve entries pass, OH and CO included.** u is inside its limit for each of them (closest: OH, 79 %), ours + u uses at most 30 % of the bar (OH), and no error grows on the finer mesh by more than u. The largest difference of T between the two halves of the reference is 5e-5 K (limit 1 K).

u = change from 200x80 to 400x160, in full + what is left of the start (the two 400x160 runs, maxCo 0.05 or 0.1 in the first 20 ms, then both 0.1) + step on 200x80 (maxCo 0.2 against 0.1). The rule was fixed on 29 Dec 23:00 UTC, before the second run was there (30 Dec 08:20 UTC).
Scored mesh 200x80. Fields: rms over the range; heat and peak T: relative; flame in mm.

| | left of the start | u | limit of u | ours | without reuse | ours + u | bar | OpenFOAM 100x40 | OpenFOAM 200x80 | ours, finer | old run, not used | |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| T | 8.8e-05 | 5.7e-04 | 2.5e-03 | 2.0e-04 | 2.2e-04 | 7.8e-04 | 1.0e-02 | 1.4e-02 | 2.6e-02 | 2.2e-04 | 2.6e-03 | ok |
| Ux | 5.7e-05 | 4.2e-04 | 2.5e-03 | 2.8e-04 | 2.9e-04 | 7.0e-04 | 8.3e-03 | 8.3e-03 | 2.2e-02 | 2.2e-04 | 1.5e-03 | ok |
| Uy | 8.1e-06 | 2.4e-04 | 1.3e-03 | 1.3e-04 | 1.3e-04 | 3.7e-04 | 2.5e-03 | 2.5e-03 | 8.4e-03 | 1.0e-04 | 3.2e-04 | ok |
| CH4 | 3.9e-05 | 2.3e-04 | 1.5e-03 | 1.4e-04 | 1.5e-04 | 3.7e-04 | 3.0e-03 | 3.0e-03 | 8.8e-03 | 1.7e-04 | 1.7e-03 | ok |
| O2 | 7.9e-05 | 5.5e-04 | 2.5e-03 | 2.1e-04 | 2.3e-04 | 7.7e-04 | 1.0e-02 | 1.3e-02 | 2.2e-02 | 1.7e-04 | 2.2e-03 | ok |
| CO2 | 9.6e-05 | 6.5e-04 | 2.5e-03 | 2.5e-04 | 2.8e-04 | 9.0e-04 | 1.0e-02 | 1.6e-02 | 2.8e-02 | 2.6e-04 | 2.5e-03 | ok |
| H2O | 8.4e-05 | 5.9e-04 | 2.5e-03 | 2.2e-04 | 2.4e-04 | 8.1e-04 | 1.0e-02 | 1.6e-02 | 2.8e-02 | 2.1e-04 | 2.6e-03 | ok |
| CO | 1.6e-04 | 1.1e-03 | 2.5e-03 | 7.8e-04 | 6.1e-04 | 1.9e-03 | 1.0e-02 | 3.8e-02 | 5.0e-02 | 4.5e-04 | 4.8e-03 | ok |
| OH | 2.3e-04 | 2.0e-03 | 2.5e-03 | 1.1e-03 | 1.1e-03 | 3.0e-03 | 1.0e-02 | 6.5e-02 | 5.9e-02 | 5.4e-04 | 7.1e-03 | ok |
| heat | 1.9e-05 | 2.7e-04 | 2.5e-03 | 3.6e-04 | 4.7e-04 | 6.3e-04 | 8.0e-03 | 8.0e-03 | 1.7e-02 | 5.8e-05 | 2.4e-04 | ok |
| peak_T | 1.9e-05 | 1.9e-04 | 1.3e-03 | 2.2e-04 | 1.9e-04 | 4.2e-04 | 5.0e-03 | 3.7e-02 | 2.5e-02 | 1.2e-05 | 2.5e-04 | ok |
| flame_mm | 6.0e-04 | 2.1e-03 | 2.4e-02 | 2.7e-04 | 1.2e-04 | 2.3e-03 | 4.8e-02 | 4.8e-02 | 1.4e-01 | 1.6e-03 | 1.8e-02 | ok |

- **The start has faded:** the two fine runs differ 6 to 27 times less at 0.2 s than at 0.1 s, for every quantity (T 9.3e-4 to 8.8e-5, OH 2.3e-3 to 2.3e-4, flame 3.7e-3 to 6.0e-4 mm).
- **The old run at maxCo 0.2 is shown and not used.** It was unstable in the first 30 ms, and it differs from the reference by 2.6e-3 (T) to 7.1e-3 (OH) at 0.2 s, 30 times more than the second run does. With it in u, seven entries (T, CH4, O2, CO2, H2O, CO, OH) would be over their limit. So a bad start can still be seen at 0.2 s.
- Species off by more than 1 % / 10 % of their range, of 52, not gated: ours 6 / 1 (CH2CHO, 11 %), without reuse of chemistry 4 / 0, TDAC tutorial 50 / 14, on 200x80 50 / 8.
- NO, reported and not gated: ours 4.0e-3, u 4.6e-3, TDAC tutorial 1.8e-1.
- OpenFOAM with TDAC on 200x80 is information and sets no bar.

Raw: tables in `raw/table.txt`, all numbers in `raw/gri2-*.json`, scripts `raw/acc-gri2.sh`, `raw/ref2.sh`.
