# OpenFOAM as shipped on 100x40 and 200x80, against the 400x160 references (O-022, O-027)

Evaluation only, no new run (host6, 2026-12-29, 22:50 UTC). OpenFOAM v2606, tutorial settings (maxCo 0.4); the two meshes differ in nothing else. GRI with TDAC as in the tutorial. References: record `o022-reference-one-reaction-400x160`; GRI `G4-lin-co005-co01`.
Script: `raw/bothof.sh`. Every quantity for every run, with ours, ours without reuse and plain GRI: `raw/both-meshes.txt`.

**The bar is OpenFOAM on the tutorial mesh, 100x40 (ADR-0010). The 200x80 column is information.**
**GRI at 0.2 s is preliminary:** the time step's part of u needs a second run on 400x160, which is still going. Nothing is scored there yet.

| error against the reference | T, 100x40 | T, 200x80 | heat, 100x40 | heat, 200x80 | flame [mm], 100x40 | flame [mm], 200x80 |
|---|---|---|---|---|---|---|
| one reaction, 0.1 s | 3.0e-2 | 5.3e-2 | 8.9e-2 | 1.8e-1 | 0.014 | 0.192 |
| one reaction, 0.2 s | 1.1e-2 | 2.4e-2 | 6.9e-3 | 1.4e-2 | 0.087 | 0.040 |
| one reaction, 0.3 s | 1.0e-2 | 5.9e-3 | 6.0e-3 | 2.7e-3 | 0.129 | 0.075 |
| one reaction, 0.5 s | 1.0e-2 | 5.7e-3 | 6.1e-3 | 3.8e-3 | 0.135 | 0.100 |
| GRI (TDAC), 0.1 s | 2.9e-2 | 4.7e-2 | 9.0e-2 | 1.8e-1 | 0.102 | 0.239 |
| GRI (TDAC), 0.2 s | 1.4e-2 | 2.6e-2 | 8.0e-3 | 1.7e-2 | 0.048 | 0.140 |

- **A finer mesh does not make the tutorial better during ignition.** At 0.1 s it is worse in every quantity, by up to 14 times (flame position, one reaction). At 0.2 s most are still worse. The error is mostly the time step, and on the finer mesh the step is about half as long. Why it is worse all the same was not looked into.
- **In the settled one-reaction flame the finer mesh is better:** T 5.7e-3 instead of 1.0e-2, Uy 4.7e-4 instead of 1.5e-3.
- **Our one-reaction result against a bar from 200x80** (not the rule, checked for information): ours + u would stay below it for all 40 entries, also for the flame position at 0.1 s that we miss under the rule. In exchange, u of Uy at 0.5 s would be above half of OpenFOAM's error, and Uy there would use 95 % of the bar. So this bar would not make the case claimable either. **The rule was fixed before the runs and stays; the miss stays a miss.**

Species off by more than 1 % / 10 % of their own range, of 52:

| GRI | TDAC 100x40 | TDAC 200x80 | plain GRI 100x40 | ours 200x80 | ours without reuse | ours 400x160 |
|---|---|---|---|---|---|---|
| 0.1 s | 52 / 18 | 52 / 18 | 52 / 17 | 12 / 0 | 9 / 0 | 3 / 0 |
| 0.2 s | 50 / 14 | 50 / 8 | 50 / 13 | 6 / 1 | 4 / 0 | 1 / 0 |

Ours over 10 % at 0.2 s: CH2CHO, 11 % (without reuse 4.6 %, on 400x160 3.3 %). Reuse of chemistry costs accuracy in this trace species.
