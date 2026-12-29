# Module: chemistry

**Owner of last major change:** aniruddh · **Task(s):** O-024 · **ADR:** 0011 (proposed) covers the coupling

## Purpose
Integrates the chemistry of many independent cells over one flow step, with the same rate equations as OpenFOAM v2606: at constant pressure
with a transport source (for our solver) or at fixed density (OpenFOAM's form, for comparisons).

## Interface
```cpp
Mechanism read_openfoam(reactions_file, thermo_file);       // e.g. the tutorial's reactionsGRI and thermo.compressibleGasGRI
Integrator in(mechanism);
in.advance(cells, dt, y, h, tolerance, stats, steps);       // y: cells x (species + 1), concentrations [kmol/m^3] then T [K]
in.advance_constant_pressure(cells, dt, p, y, source, h, tolerance, stats, steps);  // y: moles per mass n = Y/W [kmol/kg], then T
in.rhs(y, dydt);                                            // one cell, for checks
```
`h` holds one step size per cell: pass 0 the first time, then keep the array between flow steps. `steps` returns the steps each cell took, which
is the cost to balance on. No MPI and no shared state, so ranks or threads can each call `advance` on their own cells.

With a `Kept` (one per rank, `resize(cells, in.entries())`) and `id`, row `r` uses the factorised matrix that cell `id[r]` had in the last flow steps; see below.

`source` has the shape of `y`: $s_i = \mathrm{d}n_i/\mathrm{d}t$ from transport [kmol/(kg s)] and, last, the rate $s_h$ of the **absolute** enthalpy (formation plus sensible) [J/(kg s)].
The constant-pressure form never clips, so $(y_\text{out}-y_\text{in})/\Delta t - s$ is the mean chemical rate and conserves the elements. Trace species can go slightly negative; ADR-0011 accepts that. `advance` clips at zero on exit. `tolerance.abs_c` is in the units of `y`.

## Algorithm
At constant pressure, with $\rho = p/(R\,T\sum n_i)$:
$$\dot n_i = \frac{\omega_i(\rho n, T)}{\rho} + s_i, \qquad \dot T = \frac{s_h - \sum_i h_i\,\dot n_i}{\sum_i n_i\,c_{p,i}}$$
The Jacobian leaves out how $\rho$ depends on $n$ (a dense column otherwise); the W-method keeps its order. `advance` solves instead
$$\dot c_i = \omega_i(c, T), \qquad \dot T = -\frac{\sum_i h_i\,\omega_i}{\sum_i c_i\,c_{p,i}}$$
at fixed density, as in OpenFOAM's `StandardChemistryModel`. Both use the same rates: Arrhenius, third-body, Lindemann and Troe rates; reverse rates from $K_c$ with a
standard pressure of 1 bar (CHEMKIN uses 1 atm).

- **Time integration:** ROS34PW2 (Rang & Angermann 2005), a stiffly accurate W-method: order 3 with an embedded order 2 for step control. Its order does not
  depend on the Jacobian being exact. With `tolerance.stages = 2`: ROS2 (Verwer et al. 1999), also a W-method, order 2 with an embedded order 1, L-stable. It does half the rate evaluations and solves per step,
  but takes more steps for the same tolerance. GRI uses two stages: 7 % off the whole run on 200x80 with 4 ranks, gated errors no larger (record `o029-two-stages`).
- **Jacobian:** analytical, including the energy row. Left out: the derivatives of the third-body concentrations and of the fall-off broadening
  ([card](../../../../kb/techniques/sparse-w-method-chemistry.md)).
- **Reverse rates:** with $s_i = \frac{p^\circ}{RT}\,e^{-g_i/RT}$ for each species, $1/K_c = \prod_\text{reactants} s_i \,/ \prod_\text{products} s_j$. So one exponential per species serves all reversible reactions
  (53 instead of 309 with GRI, and no sums of $\ln K_c$). It is exact. The product takes reactants and products in turns, because $s_i$ alone reaches $e^{\pm 300}$ in cold gas.
- **Linear algebra:** LU without pivoting on a fixed sparse pattern (1393 entries for GRI's 54 unknowns), ordered once by the Markowitz rule, $T$ last.
- **Kept matrices** (optional): a cell whose last integration was a single step over all of $\Delta t$ keeps its factorised matrix, in 32 bits. While $\Delta t$ stays within 2 % and the matrix was used again fewer than
  `max_age` times, the cell first tries one step with it: no Jacobian and no LU. A W-method keeps its order with any matrix, and the error test decides as always. If it fails, the row is integrated as if there had been no try.
  Such a step conserves the elements only to the rounding of the 32-bit matrix (about 1e-11 of the mass in the unit test), not to that of 64 bits.
- **SIMD:** `W` cells advance together. Every step builds its own Jacobian, so a lane that finishes a cell takes the next one at once. Lanes
  idle only at the end of the list.
- **First step:** each cell remembers the first step size that was accepted, because every flow step disturbs it in the same way.

## Performance notes
`simd_math.hpp` holds `exp` and `log` that the compiler can vectorise on any ISA. The build needs `-fno-math-errno -fno-trapping-math`; do not
use `-ffast-math`. Set the lane count with `-DCF2D_LANES=`. Measured cost and error: run record `o024-kernel-wp2`.
Build with `-DCF2D_CHEM_PROFILE=ON` to get the time of each part in `Stats::seconds`; `tools/chem_check` prints it. Leave it off for timing runs.
Where the time goes with GRI (record `o028-chemistry-profile`): rate constants and thermodynamics 36 %, rates with the Jacobian 22 %, other rates 14 %, triangular solves 14 %, LU 10 %, the rest 3 %.
An integration step costs the same in every cell, so cost follows the number of steps.
It also holds `vmax`, a maximum by value. Use it instead of `std::max` inside `omp simd` loops: nested `std::max` calls on temporaries gave wrong results there with GCC 11.

## Tests
`tests/test_chemistry.cpp`, on a small made-up mechanism: convergence with tolerance, conservation of atoms, and the same answer for a cell whatever its
lane or batch; at constant pressure also enthalpy, the source, and rest when source and chemistry balance. Rates agree with Cantera at flame states (`tools/cantera_rates.py`, same record), and so do whole constant-pressure steps with a source
(`tools/cantera_balance.py`). With GRI (needs the OpenFOAM files, so not in ctest): `chem_check ... ignition` against `chemFoam/gri/chemkin/senk.out`.

## Open questions / TODO
- OpenFOAM's TDAC is cheaper per cell than this kernel in the settled flame, so some reuse between steps or cells is needed.
- At very loose tolerances the error estimate is dominated by a few cells; choose the working tolerance from the flow solver's error, not here.
