# O-024: the chemistry kernel at constant pressure with a transport source (commit 735715dc)

Accuracy only, on host6 (shared, loaded), so no timing. Output: `raw/output.txt`. GRI-Mech 3.0 with OpenFOAM's 1 bar standard pressure.

**Against Cantera 3.2.0 rates integrated by SciPy's BDF (rtol 1e-8)**, 60 cells of a flame snapshot at 0.05 s, one step of 3e-4 s (`tools/cantera_balance.py`). The source mixes each cell with the
next at 0 or 300 per second. Species columns: largest error over the largest change of that species.

| source | rel tol | T error [K] | worst of CH4, O2, CO2, H2O, CO | OH |
|---|---|---|---|---|
| none | 1e-2 | 6.0e-4 | 4.6e-4 | 2.1e-3 |
| none | 1e-4 | 3.9e-5 | 1.7e-4 | 1.2e-4 |
| 300 /s | 1e-2 | 5.3e-4 | 1.4e-4 | 2.1e-3 |
| 300 /s | 1e-4 | 3.9e-5 | 2.2e-5 | 1.1e-4 |

These cells change little: at most 0.7 K without the source and 4.6 K with it. Ignition is the harder test:

**CHEMKIN ignition** (CH4-air, 1000 K, 13.5 atm). Ignition time -0.127 % from CHEMKIN's, T within 0.235 K before 0.9 of it, as with the earlier fixed-density form.
One call across the whole ignition (1.02 ignition times): T error 1.35 K at rel 1e-2 (84 steps, 40 rejected), 0.015 K at 1e-4, 1.3e-4 K at 1e-6, against rel 1e-8.

**Unchanged:** the fixed-density form gives the same output as the previous build on 100 cells at 1e-2 and 1e-4 (errors, steps, rejections). `ctest`'s test passes with 2, 4 and 8 lanes.
