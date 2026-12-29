# Scored accuracy runs of the frozen solver (O-027)

Solver 08a2fbcc (frozen by orch, 2026-12-29 19:15 UTC; tree b718ace7 of `solvers/counterflow2d`), fresh clone, ctest 3 of 3. host6, package 1, 4 ranks each, 19:18 to 19:47 UTC. **Accuracy only:** other runs shared the machine, so the wall times in `raw/runs-*.json` are not timings.
Each run is the first and only one of its kind; none was void. Errors by `cases/counterflow2d/accuracy.py` with the spec of #226 (054689ae); `raw/card-*.txt` is the output of the scorer. "ours" and "OpenFOAM" are the errors against the reference; OpenFOAM is the tutorial on 100x40 (one reaction: as shipped; GRI: TDAC).

## Result
- **GRI, scored on 200x80: every scored entry at 0.1 s passes**, at most 73 % of the bar (CO2), and the refinement rule holds. 0.2, 0.3 and 0.5 s wait for the reference.
- **One reaction, scored on 400x160: three misses, so the scorecard says NOT CLAIMABLE.** The runs count, the rules stay, nothing is repeated.
  1. *Flame position at 0.1 s:* ours 0.0135 + u 0.010 mm, bar 0.014 mm. The bar is OpenFOAM's own error, which happens to be smallest near 0.1 s (0.20 mm at 0.05 s, 0.03 mm at 0.08 s, 0.19 mm at 0.1 s if the tutorial runs on 200x80). u is also above half of it. No better reference can help: our error alone uses up the bar.
  2. *Peak T at 0.1 s on 800x320:* 1.55e-3, on 400x160 1.06e-3; it may grow by u = 3.9e-4 and grows by 4.9e-4.
  3. *Mass:* the largest error is 0.132 % on 800x320 and 0.097 % on 400x160; the rule asks that it falls. On 800x320 it comes from the very first step (t = 1e-6 s); on 400x160 the largest is at 12.9 ms. Both are below 0.2 %, and after 20 ms below 1e-6.
- The other 39 of the 40 entries of one reaction on the scored mesh pass, from 0.2 s on with at most 30 % of the bar.

| run | mesh | largest mass error | N | C | H | O |
|---|---|---|---|---|---|---|
| GRI main | 200x80 | 1.70e-3 | 1.74e-3 | 2.1e-4 | 7.0e-5 | 6.2e-5 |
| GRI main, without reuse | 200x80 | 1.70e-3 | 1.74e-3 | 2.1e-4 | 7.0e-5 | 6.2e-5 |
| GRI finer | 400x160 | 9.5e-4 | 8.9e-4 | 9.6e-5 | 3.2e-5 | 3.5e-5 |
| one reaction main | 400x160 | 9.7e-4 | 9.1e-4 | 9.6e-5 | 3.2e-5 | 3.6e-5 |
| one reaction finer | 800x320 | **1.32e-3** | 1.16e-3 | 2.3e-4 | 7.6e-5 | 4.6e-5 |

Species with GRI at 0.1 s, off by more than 1 % / 10 % of their range, of 52: ours 12 / 0, without reuse 9 / 0, finer mesh 3 / 0, TDAC tutorial 52 / 18. Without reuse the gated errors differ by at most 1e-4 at 0.1 s.

**With GRI our error at 0.1 s does not fall with the mesh either** (T 1.8e-3 on 200x80, 2.6e-3 on 400x160). The growth is within u, so the rule holds, but it is no convergence. The start, while gas flows back in through the outlets, is the likely reason (`a076-cold-cells`, `o025-mass-feedback`); not shown here.

Asymmetry of T of the references on 400x160: one reaction 0.144, 0.178, 0.198 and 0.184 K at 0.1, 0.2, 0.3 and 0.5 s; GRI 0.002 K at 0.1 s. Limit 1 K.

## Why the mass error is larger on 800x320 (diagnosis, added 20:05 UTC)
The solver's first step is 1e-6 s on every mesh. Its mass error grows as the mesh gets finer. Same frozen binary, one reaction, only the first 1e-5 s, on meshes that are not scored (`raw/first-steps.txt`); 800x320 from the scored run:

| mesh | 100x40 | 200x80 | 800x320 | 1600x640 |
|---|---|---|---|---|
| mass error after the first step | 2.2e-4 | 4.2e-4 | 1.32e-3 | 1.9e-3 |

On 100x40 to 400x160 a later event gives the largest error, and that one falls with the mesh; on 800x320 the first step overtakes it. On 1600x640 it nearly reaches the limit of 0.2 %. The step is 1e-6 s whatever the mesh, so measured in cells it gets longer.
That a shorter first step on fine meshes would cure it is an expectation and not tested. The solver is frozen; nothing was changed.

## All entries
Fields: rms over the range; heat and peak T: relative; flame in mm. "main": ours + u against the bar, and the limits on u. "refinement": the error on the finer mesh against ours + u.

**one-reaction, 0.1 s** (reference T3-mp-co00125 400x160, step series T3-mp-co005 > T3-mp-co0025 > T3-mp-co00125)

| | ours | u | ours + u | bar | OpenFOAM | main | ours, finer mesh | refinement |
|---|---|---|---|---|---|---|---|---|
| T | 2.5e-03 | 2.0e-03 | 4.5e-03 | 1.0e-02 | 3.0e-02 | ok | 2.9e-03 | ok |
| Ux | 1.4e-03 | 1.2e-03 | 2.6e-03 | 1.0e-02 | 4.6e-02 | ok | 1.5e-03 | ok |
| Uy | 5.3e-04 | 5.4e-04 | 1.1e-03 | 1.0e-02 | 2.2e-02 | ok | 6.2e-04 | ok |
| CH4 | 1.2e-03 | 1.3e-03 | 2.5e-03 | 1.0e-02 | 1.3e-02 | ok | 1.4e-03 | ok |
| O2 | 1.9e-03 | 1.8e-03 | 3.8e-03 | 1.0e-02 | 2.9e-02 | ok | 1.8e-03 | ok |
| CO2 | 2.9e-03 | 3.0e-03 | 5.9e-03 | 1.0e-02 | 5.6e-02 | ok | 2.4e-03 | ok |
| H2O | 2.9e-03 | 3.0e-03 | 5.9e-03 | 1.0e-02 | 5.6e-02 | ok | 2.4e-03 | ok |
| heat | 1.9e-03 | 7.3e-04 | 2.6e-03 | 1.0e-02 | 8.9e-02 | ok | 1.6e-03 | ok |
| peak_T | 1.1e-03 | 3.9e-04 | 1.4e-03 | 5.0e-03 | 6.7e-02 | ok | 1.6e-03 | **MISSED** |
| flame_mm | 1.3e-02 | 1.0e-02 | 2.4e-02 | 1.4e-02 | 1.4e-02 | **MISSED** | 1.4e-02 | ok |

**one-reaction, 0.2 s** (reference T3-cont-co005 400x160, step series T3-cont-co01 > T3-cont-co005)

| | ours | u | ours + u | bar | OpenFOAM | main | ours, finer mesh | refinement |
|---|---|---|---|---|---|---|---|---|
| T | 2.2e-04 | 8.0e-04 | 1.0e-03 | 1.0e-02 | 1.1e-02 | ok | 2.4e-04 | ok |
| Ux | 2.6e-04 | 6.3e-04 | 8.9e-04 | 7.9e-03 | 7.9e-03 | ok | 2.6e-04 | ok |
| Uy | 1.4e-04 | 3.2e-04 | 4.6e-04 | 2.2e-03 | 2.2e-03 | ok | 1.4e-04 | ok |
| CH4 | 1.3e-04 | 1.6e-04 | 2.9e-04 | 4.7e-03 | 4.7e-03 | ok | 1.4e-04 | ok |
| O2 | 1.7e-04 | 1.0e-03 | 1.2e-03 | 9.5e-03 | 9.5e-03 | ok | 1.6e-04 | ok |
| CO2 | 2.6e-04 | 1.2e-03 | 1.4e-03 | 1.0e-02 | 1.3e-02 | ok | 2.3e-04 | ok |
| H2O | 2.6e-04 | 1.2e-03 | 1.4e-03 | 1.0e-02 | 1.3e-02 | ok | 2.3e-04 | ok |
| heat | 5.5e-04 | 8.7e-04 | 1.4e-03 | 6.9e-03 | 6.9e-03 | ok | 5.1e-04 | ok |
| peak_T | 1.1e-04 | 4.6e-04 | 5.6e-04 | 5.0e-03 | 4.4e-02 | ok | 2.1e-04 | ok |
| flame_mm | 1.1e-03 | 3.4e-03 | 4.5e-03 | 8.7e-02 | 8.7e-02 | ok | 6.6e-04 | ok |

**one-reaction, 0.3 s** (reference T3-cont-co005 400x160, step series T3-cont-co01 > T3-cont-co005)

| | ours | u | ours + u | bar | OpenFOAM | main | ours, finer mesh | refinement |
|---|---|---|---|---|---|---|---|---|
| T | 1.8e-04 | 6.1e-04 | 7.9e-04 | 1.0e-02 | 1.0e-02 | ok | 1.8e-04 | ok |
| Ux | 2.5e-04 | 5.9e-04 | 8.4e-04 | 5.5e-03 | 5.5e-03 | ok | 2.3e-04 | ok |
| Uy | 1.4e-04 | 3.1e-04 | 4.4e-04 | 1.5e-03 | 1.5e-03 | ok | 1.3e-04 | ok |
| CH4 | 7.3e-05 | 8.6e-05 | 1.6e-04 | 1.6e-03 | 1.6e-03 | ok | 7.4e-05 | ok |
| O2 | 2.2e-04 | 7.6e-04 | 9.8e-04 | 1.0e-02 | 1.1e-02 | ok | 2.1e-04 | ok |
| CO2 | 2.4e-04 | 7.7e-04 | 1.0e-03 | 1.0e-02 | 1.2e-02 | ok | 2.2e-04 | ok |
| H2O | 2.4e-04 | 7.7e-04 | 1.0e-03 | 1.0e-02 | 1.2e-02 | ok | 2.2e-04 | ok |
| heat | 5.2e-04 | 9.6e-04 | 1.5e-03 | 6.0e-03 | 6.0e-03 | ok | 5.0e-04 | ok |
| peak_T | 6.6e-05 | 5.8e-04 | 6.5e-04 | 5.0e-03 | 4.4e-02 | ok | 1.6e-04 | ok |
| flame_mm | 7.0e-04 | 2.8e-03 | 3.5e-03 | 1.0e-01 | 1.3e-01 | ok | 1.9e-04 | ok |

**one-reaction, 0.5 s** (reference T3-cont-co01 400x160, step series T2-bal-co01 > T2-bal-co005)

| | ours | u | ours + u | bar | OpenFOAM | main | ours, finer mesh | refinement |
|---|---|---|---|---|---|---|---|---|
| T | 1.9e-04 | 5.3e-04 | 7.2e-04 | 1.0e-02 | 1.0e-02 | ok | 1.8e-04 | ok |
| Ux | 2.6e-04 | 6.2e-04 | 8.8e-04 | 5.5e-03 | 5.5e-03 | ok | 2.5e-04 | ok |
| Uy | 1.4e-04 | 3.1e-04 | 4.4e-04 | 1.5e-03 | 1.5e-03 | ok | 1.3e-04 | ok |
| CH4 | 4.8e-05 | 1.3e-04 | 1.8e-04 | 1.2e-03 | 1.2e-03 | ok | 4.8e-05 | ok |
| O2 | 2.4e-04 | 6.7e-04 | 9.0e-04 | 1.0e-02 | 1.2e-02 | ok | 2.3e-04 | ok |
| CO2 | 2.4e-04 | 6.9e-04 | 9.3e-04 | 1.0e-02 | 1.3e-02 | ok | 2.3e-04 | ok |
| H2O | 2.4e-04 | 6.9e-04 | 9.3e-04 | 1.0e-02 | 1.3e-02 | ok | 2.3e-04 | ok |
| heat | 4.2e-04 | 9.1e-04 | 1.3e-03 | 6.1e-03 | 6.1e-03 | ok | 4.0e-04 | ok |
| peak_T | 7.9e-05 | 5.6e-04 | 6.4e-04 | 5.0e-03 | 4.4e-02 | ok | 1.6e-04 | ok |
| flame_mm | 3.2e-04 | 2.7e-03 | 3.0e-03 | 1.0e-01 | 1.4e-01 | ok | 2.1e-04 | ok |

**gri, 0.1 s** (reference G4-lin-co005-co01 400x160, step series G4-lin-co01 > G4-lin-co005-co01)

| | ours | u | ours + u | bar | OpenFOAM | main | ours, finer mesh | refinement |
|---|---|---|---|---|---|---|---|---|
| T | 1.8e-03 | 3.4e-03 | 5.2e-03 | 1.0e-02 | 2.9e-02 | ok | 2.6e-03 | ok |
| Ux | 9.6e-04 | 1.9e-03 | 2.9e-03 | 1.0e-02 | 4.4e-02 | ok | 1.5e-03 | ok |
| Uy | 3.2e-04 | 6.4e-04 | 9.6e-04 | 1.0e-02 | 2.3e-02 | ok | 4.5e-04 | ok |
| CH4 | 1.1e-03 | 2.1e-03 | 3.2e-03 | 1.0e-02 | 1.8e-02 | ok | 1.3e-03 | ok |
| O2 | 1.6e-03 | 2.8e-03 | 4.4e-03 | 1.0e-02 | 2.7e-02 | ok | 2.3e-03 | ok |
| CO2 | 2.6e-03 | 4.7e-03 | 7.3e-03 | 1.0e-02 | 5.4e-02 | ok | 3.2e-03 | ok |
| H2O | 2.5e-03 | 4.7e-03 | 7.2e-03 | 1.0e-02 | 6.4e-02 | ok | 3.0e-03 | ok |
| CO | 3.4e-03 | 7.2e-03 | 1.1e-02 | 1.0e-02 | 1.0e-01 | not scored | 5.2e-03 | ok |
| OH | 5.0e-03 | 9.8e-03 | 1.5e-02 | 1.0e-02 | 8.1e-02 | not scored | 7.3e-03 | ok |
| heat | 1.2e-03 | 2.5e-03 | 3.7e-03 | 1.0e-02 | 9.0e-02 | ok | 5.0e-04 | ok |
| peak_T | 3.9e-04 | 7.5e-04 | 1.1e-03 | 5.0e-03 | 6.1e-02 | ok | 4.1e-04 | ok |
| flame_mm | 9.1e-03 | 1.7e-02 | 2.6e-02 | 1.0e-01 | 1.0e-01 | ok | 1.3e-02 | ok |
