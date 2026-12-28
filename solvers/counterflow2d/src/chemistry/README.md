# Module: chemistry

**Owner of last major change:** aniruddh · **Task(s):** O-024 · **ADR:** none yet (ADR-0011 will cover the coupling)

## Purpose
Integrates the chemistry of many independent cells over one flow step, with the same rate equations as OpenFOAM v2606.

## Interface
```cpp
Mechanism read_openfoam(reactions_file, thermo_file);       // e.g. the tutorial's reactionsGRI and thermo.compressibleGasGRI
Integrator in(mechanism);
in.advance(cells, dt, y, h, tolerance, stats, steps);       // y: cells x (species + 1), concentrations [kmol/m^3] then T [K]
in.rhs(y, dydt);                                            // one cell, for checks
```
`h` holds one step size per cell: pass 0 the first time, then keep the array between flow steps. `steps` returns the steps each cell took, which
is the cost to balance on. No MPI and no shared state, so ranks or threads can each call `advance` on their own cells.

## Algorithm
$$\dot c_i = \omega_i(c, T), \qquad \dot T = -\frac{\sum_i h_i\,\omega_i}{\sum_i c_i\,c_{p,i}}$$
at fixed density, as in OpenFOAM's `StandardChemistryModel`: Arrhenius, third-body, Lindemann and Troe rates; reverse rates from $K_c$ with a
standard pressure of 1 bar (CHEMKIN uses 1 atm).

- **Time integration:** ROS34PW2 (Rang & Angermann 2005), a stiffly accurate W-method: order 3 with an embedded order 2 for step control. Its order does not
  depend on the Jacobian being exact.
- **Jacobian:** analytical, including the energy row. Left out: the derivatives of the third-body concentrations and of the fall-off broadening
  ([card](../../../../kb/techniques/sparse-w-method-chemistry.md)).
- **Linear algebra:** LU without pivoting on a fixed sparse pattern (1393 entries for GRI's 54 unknowns), ordered once by the Markowitz rule, $T$ last.
- **SIMD:** `W` cells advance together. Every step builds its own Jacobian, so a lane that finishes a cell takes the next one at once. Lanes
  idle only at the end of the list.
- **First step:** each cell remembers the first step size that was accepted, because every flow step disturbs it in the same way.

## Performance notes
`simd_math.hpp` holds `exp` and `log` that the compiler can vectorise on any ISA. The build needs `-fno-math-errno -fno-trapping-math`; do not
use `-ffast-math`. Set the lane count with `-DCF2D_LANES=`. Measured cost and error: run record `o024-kernel-wp2`.
Known costs left: rate-constant evaluation at all four stages, and the Jacobian's scatter loop.

## Tests
`tests/test_chemistry.cpp`, on a small made-up mechanism: convergence with tolerance, conservation of atoms, and the same answer for a cell whatever its
lane or batch. Rates agree with Cantera at flame states (`tools/cantera_rates.py`, same record). With GRI (needs the OpenFOAM files, so not in ctest): `chem_check ... ignition` against `chemFoam/gri/chemkin/senk.out`.

## Open questions / TODO
- OpenFOAM's TDAC is cheaper per cell than this kernel in the settled flame, so some reuse between steps or cells is needed.
- At very loose tolerances the error estimate is dominated by a few cells; choose the working tolerance from the flow solver's error, not here.
