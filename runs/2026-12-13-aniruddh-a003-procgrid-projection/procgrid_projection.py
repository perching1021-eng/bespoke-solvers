#!/usr/bin/env python3
"""A-003: PROJECTED communication time per step of run.dims=auto vs MPI_Dims_create's grid at 1e3-1e5 ranks (docs: src/core/README.md).
Mirror of solvers/channel395/src/core/procgrid.cpp (cross-checked against the solver's 'process grid auto:' log line).
Network ASSUMED (spec): alpha 2 us, beta = 48 ranks / 12.5 GB/s per node. Problem family: the stock box (4 x 2 x 2) replicated
k x k in x and z, our mesh per box NXxNYxNZ; strong problem = the box count whose OpenFOAM mesh (40x50x30 per box... see --of-box)
has 1e9 cells (spec projection.strong_cells), as in bench/model/geometry.py."""
import argparse, math

def cost(Nx, Ny, Nz, py, pz, alpha=2e-6, beta=48/12.5e9, E=10, F=12, X=10, A=12):
    sx, sy, sz = Nx, Ny / py, Nz / pz
    n = sx * sy * sz
    nbrY = 2.0 * (py - 1) / py
    nbrZ = 2.0 if pz > 1 else 0.0
    bY = 8 * nbrY * (E * (sx + 2) * sz + F * sx * sz)
    bZ = 8 * nbrZ * (E * (sx + 2) * (sy + 2) + F * sx * sy)
    msgs = X * (nbrY + nbrZ)
    h = A / 2
    lat = alpha * (msgs + h * (pz - 1) + h * (py - 1))
    bw = beta * (bY + bZ + h * 8 * n * ((pz - 1) / pz + (py - 1) / py))
    return lat, bw

def valid(Nx, Ny, Nz, py, pz):
    return 1 <= py <= min(Ny, Nz) and 1 <= pz <= min(Nx, Nz)

def mpi_dims(p):   # MPI_Dims_create(p, 3, {1,0,0}): the most square pair, non-increasing
    pz = max(d for d in range(1, math.isqrt(p) + 1) if p % d == 0)
    return p // pz, pz

def auto(p, Nx, Ny, Nz):
    c = [(sum(cost(Nx, Ny, Nz, py, p // py)), py, p // py) for py in range(1, p + 1) if p % py == 0 and valid(Nx, Ny, Nz, py, p // py)]
    return min(c) if c else None

ap = argparse.ArgumentParser()
ap.add_argument("--mesh", default="60x76x90"); ap.add_argument("--of-box", default="40x50x30")
ap.add_argument("--cells", type=float, default=1e9); ap.add_argument("--check", action="store_true")
a = ap.parse_args()
if a.check:   # against the solver's log on the stock grid 40x50x30 (laptop, 2026-12-12)
    for p, want_auto, want_mpi in ((4, 3.38e3, 4.7e3), (8, 2.78e3, 3.21e3)):   # logged by channel395 on the stock grid
        t, py, pz = auto(p, 40, 50, 30); m = sum(cost(40, 50, 30, *mpi_dims(p)))
        print(f"np {p}: auto 1x{py}x{pz} {1e6*t:.3g} us (solver {want_auto:.3g}), MPI {1e6*m:.3g} us (solver {want_mpi:.3g})")
nx, ny, nz = map(int, a.mesh.split("x")); ox, oy, oz = map(int, a.of_box.split("x"))
k = max(1, round(math.sqrt(a.cells / (ox * oy * oz))))
Nx, Ny, Nz = nx * k, ny, nz * k
print(f"strong problem: {k} x {k} boxes; ours {a.mesh} per box -> {Nx} x {Ny} x {Nz} = {Nx*Ny*Nz:.3g} cells")
print(f"{'ranks':>7} {'MPI default':>14} {'valid':>6} {'T_mpi us':>10} {'auto':>12} {'T_auto us':>10} {'ratio':>6}")
for p in (1000, 4096, 10000, 32768, 100000):
    mpy, mpz = mpi_dims(p); ok = valid(Nx, Ny, Nz, mpy, mpz)
    tm = sum(cost(Nx, Ny, Nz, mpy, mpz)) if ok else float("nan")
    r = auto(p, Nx, Ny, Nz)
    if r is None:
        print(f"{p:>7} {mpy:>6}x{mpz:<7} {str(ok):>6} {1e6*tm:>10.4g} {'none valid':>12}"); continue
    t, py, pz = r
    print(f"{p:>7} {mpy:>6}x{mpz:<7} {str(ok):>6} {1e6*tm:>10.4g} {py:>5}x{pz:<6} {1e6*t:>10.4g} {tm/t if ok else float('nan'):>6.2f}")
