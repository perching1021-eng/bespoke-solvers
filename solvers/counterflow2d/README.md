# solvers/counterflow2d

Bespoke solver for the `cases/counterflow2d` flame: 2-D, low-Mach, MPI. The numerics are in ADR-0011. It runs the one-reaction case and the full GRI-Mech 3.0 case.

```bash
cmake -S solvers/counterflow2d -B build-cf2d && cmake --build build-cf2d -j && ctest --test-dir build-cf2d
# with OpenFOAM's constant/reactions and constant/thermo.compressibleGas of the tutorial in the current folder:
mpirun -np 4 build-cf2d/counterflow2d solvers/counterflow2d/config/one-reaction.ini nx=200 ny=80 out=run1
# GRI: add solvers/counterflow2d/config/gri.ini after the first file; reactionsGRI and thermo.compressibleGasGRI in the current folder
```
Needs MPI and FFTW 3. Snapshots are in OpenFOAM's format, so `cases/counterflow2d/openfoam/compare_levels.py` compares the two codes.

| Path | What |
|---|---|
| `src/main.cpp`, `config/` | driver and settings |
| `src/flow/` | the time step and the pressure solver |
| `src/balance/` | sharing the chemistry between ranks |
| `src/gas/` | density, temperature and transport properties |
| `src/grid/` | mesh blocks and halo exchange |
| `src/chemistry/` | GRI chemistry kernel, one cell per SIMD lane |
| `tools/chem_check.cpp` | ignition against CHEMKIN; error and cost of the kernel on flame states: `states` for files from `cases/counterflow2d/openfoam/chemStates` or `build_dump_app.sh`, `balanced` for this solver's own calls (`save_chemistry=1` writes `chemistry.txt` next to each snapshot) |
| `tools/cantera_rates.py`, `tools/cantera_balance.py` | the kernel's rates, and its constant-pressure steps, against Cantera |
| `tools/slow_ignition.py` | does a rule for skipping chemistry delay a slow ignition? Run it after any change to `keep_rate`, `keep_cold`, `cold`, and for any other fuel |
| `tools/gri_sparsity.py` | Jacobian sparsity and LU operation counts |
