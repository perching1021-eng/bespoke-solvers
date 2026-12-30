# The frozen solver on the tutorial's mesh, 100x40, at 0.1 m/s: accuracy for result B (O-023)

Solver 08a2fbcc, scored settings, one run per variant on 30 December 2026 (18:36 and 18:42 UTC); nothing repeated. Accuracy only: the runs shared their CPUs with another job, so their wall times mean nothing.
Rules: ADR-0010 at 3850620e, section 5. Same references and same `u` as for the scored runs (checked: identical). The reference with GRI at 0.5 s does not exist yet. Not blind: before the freeze the solver ran well over a hundred times on this mesh.

**GRI misses the bar on 100x40:** at 0.1 s CO2 (1.14e-2) and H2O (1.10e-2) are above the cap of 1.0e-2, ours + `u`. Our own errors are 6.6e-3 and 6.3e-3; `u` is 4.7e-3 in both. The other 8 scored entries at 0.1 s and all 12 at 0.2 and at 0.3 s pass.
**One reaction:** 39 of 40 entries pass. The flame position at 0.1 s is INCOMPLETE, as on the scored mesh, because of the same `u`.

- With GRI our errors are 2.3 to 4.6 times those on 200x80 at 0.1 s, and 2 to 8 times at 0.2 s (flame position 24 times). At 0.1 s the TDAC tutorial on 100x40 is 5 to 34 times worse than ours on the same mesh.
- One reaction at 0.1 s: T is off by 5.6e-4 here and by 2.5e-3 on 400x160. So at 0.1 s a coarser mesh can look better by chance; `u` (2.0e-3) covers most of that difference.
- **Mass:** largest error 0.355 % in both runs, at 0.18 ms; N 0.36 %. Above the limit of 0.2 % that holds on the scored mesh, and the same value as before the freeze (ADR-0010, section 8). Printed, not gated.
- All species, GRI: more than 1 % off: 39, 34, 33 of 52 at 0.1, 0.2, 0.3 s; more than 10 %: 1 each. The tutorial: 52, 50, 50 and 18, 14, 13.

`raw/table.md` was made by `raw/acc-tut.sh`; the last column says ok, MISSED, INCOMPLETE (`u` over its limit) or not scored.


gri, 0.1 s: reference G4-lin-co005-co01 400x160 at 0.1 s; same u and reference as the scored run: True; run gri-tutorial-mesh 100x40
| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |
|---|---|---|---|---|---|---|---|
| T | 4.7e-03 | 3.4e-03 | 8.1e-03 | 1.0e-02 | 2.9e-02 | 1.8e-03 | ok |
| Ux | 2.7e-03 | 1.9e-03 | 4.6e-03 | 1.0e-02 | 4.4e-02 | 9.6e-04 | ok |
| Uy | 8.7e-04 | 6.4e-04 | 1.5e-03 | 1.0e-02 | 2.3e-02 | 3.2e-04 | ok |
| CH4 | 2.9e-03 | 2.1e-03 | 5.1e-03 | 1.0e-02 | 1.8e-02 | 1.1e-03 | ok |
| O2 | 4.4e-03 | 2.8e-03 | 7.2e-03 | 1.0e-02 | 2.7e-02 | 1.6e-03 | ok |
| CO2 | 6.6e-03 | 4.7e-03 | 1.1e-02 | 1.0e-02 | 5.4e-02 | 2.6e-03 | MISSED |
| H2O | 6.3e-03 | 4.7e-03 | 1.1e-02 | 1.0e-02 | 6.4e-02 | 2.5e-03 | MISSED |
| CO | 9.7e-03 | 7.2e-03 | 1.7e-02 | 1.0e-02 | 1.0e-01 | 3.4e-03 | not scored |
| OH | 1.4e-02 | 9.8e-03 | 2.4e-02 | 1.0e-02 | 8.1e-02 | 5.0e-03 | not scored |
| heat | 4.0e-03 | 2.5e-03 | 6.4e-03 | 1.0e-02 | 9.0e-02 | 1.2e-03 | ok |
| peak_T | 1.8e-03 | 7.5e-04 | 2.6e-03 | 5.0e-03 | 6.1e-02 | 3.9e-04 | ok |
| flame_mm | 2.1e-02 | 1.7e-02 | 3.8e-02 | 1.0e-01 | 1.0e-01 | 9.1e-03 | ok |

gri, 0.2 s: reference G4-lin-co005-co01 400x160 at 0.2 s; same u and reference as the scored run: True; run gri-tutorial-mesh 100x40
| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |
|---|---|---|---|---|---|---|---|
| T | 9.6e-04 | 5.7e-04 | 1.5e-03 | 1.0e-02 | 1.4e-02 | 2.0e-04 | ok |
| Ux | 9.3e-04 | 4.2e-04 | 1.4e-03 | 8.3e-03 | 8.3e-03 | 2.8e-04 | ok |
| Uy | 2.9e-04 | 2.4e-04 | 5.3e-04 | 2.5e-03 | 2.5e-03 | 1.3e-04 | ok |
| CH4 | 3.6e-04 | 2.3e-04 | 5.9e-04 | 3.0e-03 | 3.0e-03 | 1.4e-04 | ok |
| O2 | 1.0e-03 | 5.5e-04 | 1.6e-03 | 1.0e-02 | 1.3e-02 | 2.1e-04 | ok |
| CO2 | 1.3e-03 | 6.5e-04 | 1.9e-03 | 1.0e-02 | 1.6e-02 | 2.5e-04 | ok |
| H2O | 9.7e-04 | 5.9e-04 | 1.6e-03 | 1.0e-02 | 1.6e-02 | 2.2e-04 | ok |
| CO | 5.4e-03 | 1.1e-03 | 6.5e-03 | 1.0e-02 | 3.8e-02 | 7.8e-04 | ok |
| OH | 6.1e-03 | 2.0e-03 | 8.1e-03 | 1.0e-02 | 6.5e-02 | 1.1e-03 | ok |
| heat | 2.0e-03 | 2.7e-04 | 2.3e-03 | 8.0e-03 | 8.0e-03 | 3.6e-04 | ok |
| peak_T | 1.7e-03 | 1.9e-04 | 1.9e-03 | 5.0e-03 | 3.7e-02 | 2.2e-04 | ok |
| flame_mm | 6.5e-03 | 2.1e-03 | 8.5e-03 | 4.8e-02 | 4.8e-02 | 2.7e-04 | ok |

gri, 0.3 s: reference G4-lin-co005-co01-b 400x160 at 0.3 s; same u and reference as the scored run: True; run gri-tutorial-mesh 100x40
| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |
|---|---|---|---|---|---|---|---|
| T | 7.5e-04 | 3.4e-04 | 1.1e-03 | 1.0e-02 | 1.1e-02 | 1.3e-04 | ok |
| Ux | 8.5e-04 | 2.8e-04 | 1.1e-03 | 5.1e-03 | 5.1e-03 | 2.5e-04 | ok |
| Uy | 2.8e-04 | 2.4e-04 | 5.2e-04 | 1.5e-03 | 1.5e-03 | 1.3e-04 | ok |
| CH4 | 1.4e-04 | 1.0e-04 | 2.4e-04 | 1.3e-03 | 1.3e-03 | 3.0e-05 | ok |
| O2 | 7.2e-04 | 3.2e-04 | 1.0e-03 | 1.0e-02 | 1.3e-02 | 1.2e-04 | ok |
| CO2 | 9.4e-04 | 4.0e-04 | 1.3e-03 | 1.0e-02 | 1.3e-02 | 1.7e-04 | ok |
| H2O | 5.4e-04 | 3.2e-04 | 8.6e-04 | 1.0e-02 | 1.2e-02 | 8.6e-05 | ok |
| CO | 4.2e-03 | 8.1e-04 | 5.0e-03 | 1.0e-02 | 3.0e-02 | 6.9e-04 | ok |
| OH | 6.0e-03 | 1.5e-03 | 7.5e-03 | 1.0e-02 | 6.6e-02 | 9.9e-04 | ok |
| heat | 2.1e-03 | 3.2e-04 | 2.4e-03 | 7.2e-03 | 7.2e-03 | 4.4e-04 | ok |
| peak_T | 1.6e-03 | 1.9e-04 | 1.8e-03 | 5.0e-03 | 3.6e-02 | 2.0e-04 | ok |
| flame_mm | 5.8e-03 | 1.1e-03 | 6.9e-03 | 2.6e-02 | 2.6e-02 | 9.2e-04 | ok |

gri 0.5 s: no reference yet

one-reaction, 0.1 s: reference T3-mp-co00125 400x160 at 0.1 s; same u and reference as the scored run: True; run one-reaction-tutorial-mesh 100x40
| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |
|---|---|---|---|---|---|---|---|
| T | 5.6e-04 | 2.0e-03 | 2.5e-03 | 1.0e-02 | 3.0e-02 | 2.5e-03 | ok |
| Ux | 1.2e-03 | 1.2e-03 | 2.4e-03 | 1.0e-02 | 4.6e-02 | 1.4e-03 | ok |
| Uy | 3.7e-04 | 5.4e-04 | 9.1e-04 | 1.0e-02 | 2.2e-02 | 5.3e-04 | ok |
| CH4 | 2.2e-04 | 1.3e-03 | 1.5e-03 | 1.0e-02 | 1.3e-02 | 1.2e-03 | ok |
| O2 | 5.4e-04 | 1.8e-03 | 2.4e-03 | 1.0e-02 | 2.9e-02 | 1.9e-03 | ok |
| CO2 | 2.3e-03 | 3.0e-03 | 5.3e-03 | 1.0e-02 | 5.6e-02 | 2.9e-03 | ok |
| H2O | 2.3e-03 | 3.0e-03 | 5.3e-03 | 1.0e-02 | 5.6e-02 | 2.9e-03 | ok |
| heat | 3.2e-03 | 7.3e-04 | 3.9e-03 | 1.0e-02 | 8.9e-02 | 1.9e-03 | ok |
| peak_T | 1.0e-03 | 3.9e-04 | 1.4e-03 | 5.0e-03 | 6.7e-02 | 1.1e-03 | ok |
| flame_mm | 9.3e-03 | 1.0e-02 | 2.0e-02 | 1.4e-02 | 1.4e-02 | 1.3e-02 | INCOMPLETE |

one-reaction, 0.2 s: reference T3-cont-co005 400x160 at 0.2 s; same u and reference as the scored run: True; run one-reaction-tutorial-mesh 100x40
| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |
|---|---|---|---|---|---|---|---|
| T | 5.6e-04 | 8.0e-04 | 1.4e-03 | 1.0e-02 | 1.1e-02 | 2.2e-04 | ok |
| Ux | 9.0e-04 | 6.3e-04 | 1.5e-03 | 7.9e-03 | 7.9e-03 | 2.6e-04 | ok |
| Uy | 2.1e-04 | 3.2e-04 | 5.3e-04 | 2.2e-03 | 2.2e-03 | 1.4e-04 | ok |
| CH4 | 9.6e-05 | 1.6e-04 | 2.6e-04 | 4.7e-03 | 4.7e-03 | 1.3e-04 | ok |
| O2 | 7.0e-04 | 1.0e-03 | 1.7e-03 | 9.5e-03 | 9.5e-03 | 1.7e-04 | ok |
| CO2 | 7.3e-04 | 1.2e-03 | 1.9e-03 | 1.0e-02 | 1.3e-02 | 2.6e-04 | ok |
| H2O | 7.3e-04 | 1.2e-03 | 1.9e-03 | 1.0e-02 | 1.3e-02 | 2.6e-04 | ok |
| heat | 1.1e-03 | 8.7e-04 | 1.9e-03 | 6.9e-03 | 6.9e-03 | 5.5e-04 | ok |
| peak_T | 1.7e-03 | 4.6e-04 | 2.2e-03 | 5.0e-03 | 4.4e-02 | 1.1e-04 | ok |
| flame_mm | 7.6e-03 | 3.4e-03 | 1.1e-02 | 8.7e-02 | 8.7e-02 | 1.1e-03 | ok |

one-reaction, 0.3 s: reference T3-cont-co005 400x160 at 0.3 s; same u and reference as the scored run: True; run one-reaction-tutorial-mesh 100x40
| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |
|---|---|---|---|---|---|---|---|
| T | 5.2e-04 | 6.1e-04 | 1.1e-03 | 1.0e-02 | 1.0e-02 | 1.8e-04 | ok |
| Ux | 8.7e-04 | 5.9e-04 | 1.5e-03 | 5.5e-03 | 5.5e-03 | 2.5e-04 | ok |
| Uy | 2.0e-04 | 3.1e-04 | 5.1e-04 | 1.5e-03 | 1.5e-03 | 1.4e-04 | ok |
| CH4 | 1.1e-04 | 8.6e-05 | 2.0e-04 | 1.6e-03 | 1.6e-03 | 7.3e-05 | ok |
| O2 | 6.5e-04 | 7.6e-04 | 1.4e-03 | 1.0e-02 | 1.1e-02 | 2.2e-04 | ok |
| CO2 | 6.9e-04 | 7.7e-04 | 1.5e-03 | 1.0e-02 | 1.2e-02 | 2.4e-04 | ok |
| H2O | 6.9e-04 | 7.7e-04 | 1.5e-03 | 1.0e-02 | 1.2e-02 | 2.4e-04 | ok |
| heat | 1.1e-03 | 9.6e-04 | 2.0e-03 | 6.0e-03 | 6.0e-03 | 5.2e-04 | ok |
| peak_T | 1.9e-03 | 5.8e-04 | 2.5e-03 | 5.0e-03 | 4.4e-02 | 6.6e-05 | ok |
| flame_mm | 1.2e-02 | 2.8e-03 | 1.5e-02 | 1.0e-01 | 1.3e-01 | 7.0e-04 | ok |

one-reaction, 0.5 s: reference T3-cont-co01 400x160 at 0.5 s; same u and reference as the scored run: True; run one-reaction-tutorial-mesh 100x40
| | ours 100x40 | u | ours + u | bar | OpenFOAM 100x40 | ours, scored mesh | |
|---|---|---|---|---|---|---|---|
| T | 5.2e-04 | 5.3e-04 | 1.0e-03 | 1.0e-02 | 1.0e-02 | 1.9e-04 | ok |
| Ux | 8.7e-04 | 6.2e-04 | 1.5e-03 | 5.5e-03 | 5.5e-03 | 2.6e-04 | ok |
| Uy | 2.1e-04 | 3.1e-04 | 5.1e-04 | 1.5e-03 | 1.5e-03 | 1.4e-04 | ok |
| CH4 | 1.1e-04 | 1.3e-04 | 2.4e-04 | 1.2e-03 | 1.2e-03 | 4.8e-05 | ok |
| O2 | 6.4e-04 | 6.7e-04 | 1.3e-03 | 1.0e-02 | 1.2e-02 | 2.4e-04 | ok |
| CO2 | 6.8e-04 | 6.9e-04 | 1.4e-03 | 1.0e-02 | 1.3e-02 | 2.4e-04 | ok |
| H2O | 6.8e-04 | 6.9e-04 | 1.4e-03 | 1.0e-02 | 1.3e-02 | 2.4e-04 | ok |
| heat | 9.9e-04 | 9.1e-04 | 1.9e-03 | 6.1e-03 | 6.1e-03 | 4.2e-04 | ok |
| peak_T | 1.9e-03 | 5.6e-04 | 2.5e-03 | 5.0e-03 | 4.4e-02 | 7.9e-05 | ok |
| flame_mm | 1.3e-02 | 2.7e-03 | 1.5e-02 | 1.0e-01 | 1.4e-01 | 3.2e-04 | ok |
