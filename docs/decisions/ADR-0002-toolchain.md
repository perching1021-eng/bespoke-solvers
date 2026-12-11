# ADR-0002: Toolchain

- **Status:** Accepted
- **Date:** 2026-12-11
- **Deciders:** Aniruddh

## Context
The target is strong and weak scaling up to ~$10^5$ cores on CPU clusters (IISc). OpenFOAM is C++.
Both humans should be able to read the code.

## Decision
C++17, MPI for distributed memory, OpenMP for threads, CMake ≥ 3.20 as the build system. Tooling is in
Python (stdlib only). C++17 rather than 20 because cluster compilers often lag. Any third-party library
needs its own ADR. The likely first one is FFTW3, if ADR-0006 chooses FFT-based Poisson.

## Consequences
GPU work (Phase 2+) would add CUDA, HIP or OpenMP offload through a separate ADR. Keep data layouts flat and SoA so that port stays cheap.
