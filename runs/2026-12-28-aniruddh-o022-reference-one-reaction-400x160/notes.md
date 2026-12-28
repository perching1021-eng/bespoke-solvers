# O-022: one-reaction reference on 400x160 and its uncertainty

Follows `o022-reference-one-reaction`. OpenFOAM v2606, balanced build, linear solvers tight (1e-12; p 1e-9). Shared machines (host6, lab-4): **accuracy only, no timing**.
Made with `cases/counterflow2d/accuracy.py` of ADR-0010 (draft, #226); command in `raw/command.sh`, output in `raw/accuracy.txt`.

Reference on 400x160: maxCo 0.0125 with momentum predictor at 0.1 s; maxCo 0.05 at 0.2 and 0.3 s; maxCo 0.1 at 0.5 s. The runs to 0.2 s and later continue the run at maxCo 0.05 from 0.1 s.
$u$ = change from 200x80, in full, + change between two time steps. The limit for $u$ is a quarter of the cap: 2.5e-3 for fields and heat, 1.25e-3 for peak T, 0.025 mm for the flame.

| | 0.1 s | 0.2 s | 0.3 s | 0.5 s |
|---|---|---|---|---|
| step pair (maxCo) for $u$ | 0.025, 0.0125 | 0.1, 0.05 | 0.1, 0.05 | 0.1, 0.05 **on 200x80** |
| largest $u$ of a field | **2.2e-3** (CO2, H2O) | 1.2e-3 | 7.7e-4 | 6.9e-4 |
| $u$ of T | 1.3e-3 | 8.0e-4 | 6.1e-4 | 5.3e-4 |
| $u$ of heat | 7.3e-4 | 8.7e-4 | 9.6e-4 | 9.1e-4 |
| $u$ of peak T | 3.1e-4 | 4.6e-4 | 5.8e-4 | 5.6e-4 |
| $u$ of the flame position [mm] | 0.0068 | 0.0034 | 0.0028 | 0.0027 |
| ours 100x40, largest field error | 2.3e-3 | 9.0e-4 | 8.7e-4 | 8.7e-4 |
| ours 200x80, largest field error | 3.8e-3 | 3.4e-4 | 3.4e-4 | 3.5e-4 |

Ours is the code of #232 before its merge; the settings are those of `config/one-reaction.ini`.

## At 0.1 s the result depends on which two time steps are taken
Largest field change on 400x160 at 0.1 s: maxCo 0.05 to 0.025 **7.9e-4**; 0.025 to 0.0125 **1.2e-3**; 0.05 to 0.0125 **2.0e-3**. **Halving the step does not make the change smaller**, so this is not convergence in time.
On 200x80 both halvings give 3.4e-4.
- With the two finest steps, $u$ = 2.2e-3: inside the limit.
- With the factor of four, $u$ = 3.0e-3 for CO2 and H2O: outside it. T stays inside (2.0e-3).
- With maxCo 0.025 as the reference and its own halving, $u$ = 2.4e-3: just inside.

Our solver's error against this reference does not fall with the mesh at 0.1 s either: 2.3e-3 (100x40), 3.8e-3 (200x80). From 0.2 s on it falls 2.5 times or more.
Likely cause, not shown for 0.1 s: the inflow through the outlets in the first 8 ms, which is not converged on any mesh (first record), has not decayed fully.

## Correction
Before 28 Dec 19:00 UTC, "ours 200x80 against OpenFOAM 400x160" was quoted in messages from a run that is a 400x160 variant of the solver. The numbers above are from the merged code.
