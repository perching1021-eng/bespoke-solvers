#!/usr/bin/env python3
"""A-055 read-only audit: the multigrid level count bench/model/geometry.py step() charges vs the solver's own hierarchy rule
(PoissonMG::levelCount / nextFactors in solvers/channel395/src/core/poisson_mg.cpp, replicated here: x-z coarsening only, factor 2 or 3
(up to 7 while > 64 x-z cells), aniso 2; y never coarsened). Analysis only, no solver run."""
import math

def smallest(n, mf):
    if n <= 1: return 1
    for f in (2, 3, 5, 7):
        if f <= mf and n % f == 0: return f
    return 1

def level_count(Nx, Nz, dx, dz, mf=3, aniso=2.0):
    n = 1
    while True:
        fx, fz = smallest(Nx, mf), smallest(Nz, mf)
        if fx == 1 and fz == 1 and Nx * Nz > 64:
            fx, fz = smallest(Nx, 7), smallest(Nz, 7)
        if fx == 1 and fz == 1: return n
        hmin = min([h for f, h in ((fx, dx), (fz, dz)) if f > 1])
        fx = fx if fx > 1 and dx < aniso * hmin * (1 + 1e-12) else 1
        fz = fz if fz > 1 and dz < aniso * hmin * (1 + 1e-12) else 1
        if fx == 1 and fz == 1: return n
        Nx //= fx; Nz //= fz; dx *= fx; dz *= fz; n += 1

def model_levels(n_local, p):   # geometry.py step(): levels = ceil(log2(n)/3) + ceil(log2(p)/3)
    return math.ceil(math.log2(max(n_local, 2.0)) / 3) + math.ceil(math.log2(p) / 3)

BX, BY, BZ, LX, LZ = 40, 50, 48, 4.0, 2.0
print("check, recorded hierarchy 240x50x192 (x16 of 60x50x48, lx 16, lz 8) np 4: solver rule",
      level_count(240, 192, 16 / 240, 8 / 192), "levels (run.json: 8); model", model_levels(240 * 50 * 192 / 4, 4))
print("\nweak problem (4 boxes of 40x50x48 per rank; tiles s x s with s = 2^j so the counts factor):")
print(f"{'p':>9} {'Nx x Nz':>14} {'solver':>6} {'model':>6} {'model-solver':>12}")
for j in range(5, 11):
    s = 2 ** j; k = s * s; p = k // 4
    Nx, Nz = BX * s, BZ * s
    a = level_count(Nx, Nz, LX * s / Nx, LZ * s / Nz); m = model_levels(4 * BX * BY * BZ, p)
    print(f"{p:>9} {Nx:>6} x {Nz:<6} {a:>6} {m:>6} {m - a:>12}")
print("\nstrong problem (1e9 cells = 16,667 OpenFOAM boxes -> ours' tiles s x s, s = 128 (16,384 boxes)):")
s = 128; Nx, Nz = BX * s, BZ * s
a = level_count(Nx, Nz, LX * s / Nx, LZ * s / Nz)
print(f"  solver rule: {a} levels for {Nx} x {BY} x {Nz} (layout-independent)")
for p in (1000, 10000, 100000, 1000000):
    n = Nx * BY * Nz / p; m = model_levels(n, p)
    print(f"  p {p:>8}: n per rank {n:>10.0f}, model {m:>3}  (model - solver {m - a:+d})")
print("\nhalo bytes over levels (x-z coarsening; a face keeps its y extent): fine-face multiple sum_l r^l with r = 1/2 (factor 2) or 1/3"
      " (factor 3): 2.0 or 1.5; geometry.py uses 4/3 (3-D coarsening by 2, faces / 4 per level).")
