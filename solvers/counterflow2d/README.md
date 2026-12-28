# solvers/counterflow2d

Bespoke solver for the `cases/counterflow2d` flame. So far only the chemistry module exists (O-024); the flow solver follows ADR-0011 (O-025, O-026).

```bash
cmake -S solvers/counterflow2d -B build-cf2d && cmake --build build-cf2d -j && ctest --test-dir build-cf2d
```

| Path | What |
|---|---|
| `src/chemistry/` | GRI chemistry kernel, one cell per SIMD lane |
| `tools/chem_check.cpp` | ignition against CHEMKIN; error and cost on flame states written by `cases/counterflow2d/openfoam/chemStates` |
| `tools/cantera_rates.py`, `tools/cantera_balance.py` | the kernel's rates, and its constant-pressure steps, against Cantera |
| `tools/gri_sparsity.py` | Jacobian sparsity and LU operation counts |
