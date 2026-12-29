# O-022: GRI reference on 400x160 at 0.1 s, two runs: u of OH and CO is above b/2

OpenFOAM v2606, balanced build, tight linear solvers, momentum predictor, `linear` for species and enthalpy. Shared machines, **accuracy only**. Metric of ADR-0010 (draft, #226), computed by `raw/g7tab.py` with `cases/counterflow2d/accuracy.py`; all tables in `raw/tables.txt`.
- **Run A** (host6): maxCo 0.05 to 20 ms, then 0.1. Asymmetry at 0.1 s: 0.002 K.
- **Run B** (lab-2): maxCo 0.1 throughout. Asymmetry 0.0002 K.
- *Mesh part*: change from 200x80 (maxCo 0.2) to the reference. *Step part*: change between A and B. $u$ = their sum. Limit at 0.1 s: $b/2$.
- *Ours*: 200x80, 4 ranks, the final set of speed-ups. **Not the scored run**: the solver is not frozen.
- *OpenFOAM*: the TDAC tutorial on 100x40.

| at 0.1 s | b/2 | u, reference A | u, reference B | ours + u, A | ours + u, B | bar | e of OpenFOAM, A |
|---|---|---|---|---|---|---|---|
| T | 5e-3 | 3.4e-3 | 2.7e-3 | 5.2e-3 | 3.9e-3 | 0.01 | 2.9e-2 |
| CH4 | 5e-3 | 2.1e-3 | 1.7e-3 | 3.2e-3 | 2.5e-3 | 0.01 | 1.8e-2 |
| O2 | 5e-3 | 2.8e-3 | 2.1e-3 | 4.4e-3 | 3.0e-3 | 0.01 | 2.7e-2 |
| CO2 | 5e-3 | 4.7e-3 | 3.8e-3 | 7.3e-3 | 5.5e-3 | 0.01 | 5.4e-2 |
| H2O | 5e-3 | 4.7e-3 | 3.6e-3 | 7.2e-3 | 5.0e-3 | 0.01 | 6.4e-2 |
| **CO** | 5e-3 | **7.2e-3** | **5.7e-3** | **1.1e-2** | 7.6e-3 | 0.01 | 1.0e-1 |
| **OH** | 5e-3 | **9.8e-3** | **7.7e-3** | **1.5e-2** | **1.1e-2** | 0.01 | 8.1e-2 |
| heat | 5e-3 | 2.5e-3 | 2.0e-3 | 3.7e-3 | 2.8e-3 | 0.01 | 9.0e-2 |
| peak T | 2.5e-3 | 7.5e-4 | 1.3e-3 | 1.1e-3 | 2.2e-3 | 0.005 | 6.1e-2 |
| flame [mm] | 0.05 | 0.017 | 0.013 | 0.026 | 0.019 | 0.1 | 0.10 |

Parts for the two that are over: OH mesh 7.5e-3 (A) or 5.4e-3 (B), step 2.3e-3; CO mesh 4.7e-3 or 3.2e-3, step 2.5e-3. Ours alone: OH 5.1e-3 or 3.1e-3, CO 3.5e-3 or 1.9e-3.

- **The verdict does not depend on which run is the reference** for $u$. For ours + u it does with CO.
- With the step part taken from 200x80, as reported at 14:10 UTC, u of OH was 5.9e-3 and CO 3.6e-3. That was too small: on 400x160 the step part is 4 to 5 times larger.
- The step part (2.3e-3 to 2.5e-3) is about the change our own solver shows on this mesh when two extra snapshots shift its time steps (1.9e-3 in CO, record `a076-cold-cells`). So it is mostly the sensitivity of the first 10 ms and not an error that a smaller step removes.
  A finer mesh or step would probably not settle it. Not run (orch, 2026-12-29).
- NO is not gated: u 7.8e-3 (A), 5.3e-3 (B).
