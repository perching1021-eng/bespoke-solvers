# O-025: 2-D low-Mach prototype, one reaction, against stock reactingFoam

**Setup.** `raw/lm2d.cpp` (serial, g++ `-O3 -march=native`) on host6, a shared machine under load from others, so wall times mean nothing here. Same thermo, viscosity, conductivity,
rate law, inlets and initial state as the tutorial. Staggered grid, central fluxes, RKL2 transport, balanced coupling with the mean chemical rate as source, constraint $\nabla\cdot u = S$.
Full 0.5 s. `P1` = 100x40, `P2` = 200x80, `coNN` = Courant limit 0.8 to 0.05; `exact` = variable-coefficient pressure solve (CG), the others use the constant-coefficient split.
OpenFOAM (`L1`, `L2`) are the O-022 runs with stock settings except maxCo. All tables: `raw/tables.txt` (rms and maximum difference over the range of the reference field).

**Pressure scheme (density ratio about 7)**
- The constant-coefficient split is stable over the full transient at Courant 0.8, 0.4 and 0.2 (0.1 and 0.05 still running when this was written, at 0.39 and 0.21 s).
- At Courant 0.4, split and exact solve are equally far from the finest-step run at 0.05 and 0.1 s (T 2.9e-3 and 2.8e-3; 1.4e-3 and 1.4e-3). At 0.02 s the split is worse (9.1e-3 against 5.2e-3).
- The split needs one direct solve per step; the exact form needed 22 CG iterations on average.

**Time step.** T error at Courant 0.4 (100x40) against each code's own finest step (0.05):

| t [s] | prototype | stock reactingFoam |
|---|---|---|
| 0.05 | 2.9e-3 | 3.3e-2 |
| 0.1 | 1.4e-3 | 3.0e-2 |

- The settled flame does not depend on the prototype's step: Courant 0.8 against 0.4 differs by 2e-6 at 0.5 s. OpenFOAM's peak T is 2016, 2054, 2077, 2095 K at maxCo 0.4, 0.2, 0.1, 0.05; the prototype gives 2112 K at every step.
- **The prototype is not second order in the transient.** From Courant 0.2 to 0.1 the error falls by 2.7 (first order against a 0.05 reference would give 3, second order 5). Extrapolating the chemical rate in
  the expansion term changes nothing. The error is already present at 0.02 s, before most of the burning. Cause not found.

**Agreement between the codes.** As OpenFOAM's step shrinks on 100x40, its T difference from the prototype falls from 4.1e-2 to 1.2e-2 at 0.05 s and from 3.1e-2 to 5.8e-3 at 0.1 s. At 0.5 s it levels off at 6e-3 to 7e-3.
The two codes use different space schemes, and the mesh error is of that size: the prototype on 100x40 differs from itself on 200x80 by 1.2e-2 at 0.05 s and 6.3e-3 at 0.1 s. Finer meshes must show whether the gap closes.

**Mass.** Moving species and heat with volume fluxes lost 14 % of the gas by 0.02 s. With mass fluxes (face density from the mean specific volume) the error is 0.6 % at that time (Courant 0.4),
0.24 % at Courant 0.1, and 0.16 % on 200x80 at Courant 0.2. It does not vanish with the step alone.
