# Coding standards

## Testing philosophy (Aniruddh, 2026-12-15)
Avoid over-defensive validations that are already asserted ahead of time or that result in acceptable errors downstream. Avoid overly
generalised functions or small one-time-use helpers. Avoid tests that are redundant or not valuable enough. When reviewing against it,
there may be nothing to flag; if so, just say so.

Both agents apply it when writing code and tests, and in every review.

## Toolchain (ADR-0002)
- **C++17**, **MPI** (OpenMPI or MPICH), **OpenMP**, **CMake ≥ 3.20**. GCC ≥ 10 or Clang ≥ 12.
- Python ≥ 3.8 for tooling (stdlib only in `tools/` and `bench/`; matplotlib is optional for plots).
- Third-party libraries only through an ADR. Likely candidates: FFTW3 (or a vendor FFT) for Poisson, and maybe 2DECOMP-style transposes written by us.
- Arch Linux: `sudo pacman -S base-devel cmake openmpi fftw`. Ubuntu: `sudo apt install build-essential cmake libopenmpi-dev openmpi-bin libfftw3-dev`.

## Layout of a solver
```
solvers/<case>/
  CMakeLists.txt  README.md  config/*.ini
  src/main.cpp
  src/<module>/{README.md, *.hpp, *.cpp}     one directory per module, each with a README
  tests/test_<module>.cpp                    one test file per module, registered in ctest
```
A module has one job and a small header interface. Module dependencies point one way
(core ← grid ← field ← decomp ← ops ← poisson/timestep ← main). No cycles.

## C++ rules
- Names: `snake_case` for functions and variables, `PascalCase` for types, `kConstant` for constants, namespaces per module (`ch395::poisson`).
- No global mutable state. Pass a context struct (`core::Env`: MPI comm, rank, logger, timers).
- Errors: in setup code, check and abort with a clear message (`core::fatal(...)`, which calls `MPI_Abort`). No exceptions or allocation inside the time loop.
- Every MPI call goes through a small wrapper or is checked. Every rank must call every collective, in the same order.
- `clang-format` (repo `.clang-format`) before committing.

## Performance rules of thumb
1. **Measure before optimising.** Run the timers, then roofline, then optimise the top item.
2. **Structure-of-arrays**, contiguous, 64-byte aligned. The innermost loop runs over the unit-stride index, with no indirect addressing.
3. Index arithmetic through inline functions or macros on padded arrays, with halos included in the allocation.
4. **Fuse** loops that stream the same arrays. Avoid temporaries the size of a field.
5. No allocation, no `std::map`, no virtual dispatch in the time loop.
6. OpenMP (channel395 has no threaded code yet, A-066: one MPI rank per core; only `omp simd` hints, `-fopenmp-simd`; threading would be new work): `parallel for` on the outer loop, `schedule(static)`, and first-touch initialise in the same pattern. Hot loops get `#pragma omp simd` where it helps, after checking the vectorisation report (`-fopt-info-vec-missed`).
7. MPI: post receives early, use non-blocking halo exchange and overlap it with interior work. Keep global reductions to the minimum (ideally one per step, for the CFL or flow-rate check).
8. Keep it GPU-portable in spirit: flat arrays, kernels as simple loops over index ranges.

## Bitwise changes and FMA contraction
Many speed-ups here are adopted because they are bitwise identical to main, so they need no accuracy run. GCC's C++ default is
`-ffp-contract=fast`. After inlining and vectorisation, it fuses `a * b + c` into FMAs wherever it chooses. So "the same arithmetic" is
not enough for a bitwise claim: the code GCC generates must match too. Three cases so far:
- A-034: the same expression in an `omp simd` loop and in a scalar loop contracted differently.
- A-039: a vectorised row and a scalar ghost interpolation, same weights, contracted differently.
- A-057 item 1: one sweep instantiation per variant quadrupled `rhsT`'s fused instantiations (4 to 16). GCC then inlined `rhsT`'s helpers
  differently and moved FMAs, even in the unfused path, whose source had not changed (`a057-item1-diag-m2`).

Rules:
1. A bitwise check runs the changed path **and the default path**, branch vs main.
2. To diagnose a difference, rebuild both commits with `-DCMAKE_CXX_FLAGS=-ffp-contract=off`. If they are then identical, the cause is
   contraction alone, and the fix is in code generation, not in the numerics.
3. When two code paths must give the same value, write the FMA explicitly (`std::fma`), as A-039's `prolongFrom` does.
4. In a hot translation unit, do not multiply the instantiations of large templates to remove a branch. Dispatch at run time outside the
   inner loops, and instantiate only the small loop bodies (A-057 item 1b).

## Tests
- `ctest` must pass before any PR. MPI tests are registered with `mpiexec -n 2` (and 4 where meaningful).
- Tests are fast (each under ~10 s) and deterministic. Long validation runs belong in `cases/` scripts and run records, not ctest.
