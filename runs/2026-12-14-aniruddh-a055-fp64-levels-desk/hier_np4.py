#!/usr/bin/env python3
"""A-055 open check (desk, read-only): the solver's MG hierarchy WITH agglomeration (PoissonMG constructor / spanRatio rule,
replicated) on the np 4 calibration blocks (2 x 1 x 2, box spacing of 40x50x48 with Lx 4, Lz 2), to see whether the model's
'nn neighbours on every level' explains its 1.13-1.56x over-count of measured MG sends."""
import sys
sys.path.insert(0, "results/a055")
from levels_audit import smallest  # noqa: E402

def next_factors(Nx, Nz, hx, hz, mf=3, aniso=2.0):
    fx, fz = smallest(Nx, mf), smallest(Nz, mf)
    if fx == 1 and fz == 1 and Nx * Nz > 64:
        fx, fz = smallest(Nx, 7), smallest(Nz, 7)
    if fx == 1 and fz == 1: return 1, 1
    hmin = min([h for f, h in ((fx, hx), (fz, hz)) if f > 1])
    fx = fx if fx > 1 and hx < aniso * hmin * (1 + 1e-12) else 1
    fz = fz if fz > 1 and hz < aniso * hmin * (1 + 1e-12) else 1
    return fx, fz

def group(p, n, f, gmin=2):
    for g in range(gmin, p):
        if p % g == 0 and (n * g) % f == 0: return g
    return p

def hierarchy(Nx, Nz, px, pz, hx, hz):
    nx, nz = Nx // px, Nz // pz
    L = [("fine", Nx, Nz, px, pz, nx, nz)]
    while True:
        fx, fz = next_factors(Nx, Nz, hx, hz)
        if fx == 1 and fz == 1: break
        gx = group(px, nx, fx) if nx % fx else 1
        gz = group(pz, nz, fz) if nz % fz else 1
        if gx > 1 or gz > 1:
            px //= gx; pz //= gz; nx *= gx; nz *= gz
            L.append(("agg", Nx, Nz, px, pz, nx, nz)); continue
        Nx //= fx; Nz //= fz; nx //= fx; nz //= fz; hx *= fx; hz *= fz
        L.append(("coarse", Nx, Nz, px, pz, nx, nz))
    return L

if __name__ == "__main__":
    PTS = {"b8": (16, 16), "b32": (64, 64), "b64": (128, 128), "x22": (160, 192)}
    meas = {"b8": 630, "b32": 918, "b64": 1062, "x22": 876}
    for b, (Nx, Nz) in PTS.items():
        H = hierarchy(Nx, Nz, 2, 2, 4.0 / 40, 2.0 / 48)
        # smoothed (message-sending) levels: every non-agg level except the coarsest, on > 1 rank in some direction
        smooth = [l for l in H[:-1] if l[0] != "agg"]
        multi = [l for l in smooth if l[3] > 1 or l[4] > 1]
        nn = lambda l: (2 if l[3] > 1 else 0) + (2 if l[4] > 1 else 0)
        nbr_levels = sum(nn(l) for l in multi)
        aggs = sum(1 for l in H if l[0] == "agg")
        print(f"{b}: {len(H)} entries, {aggs} agglomerations, smoothed levels {len(smooth)}, on >1 rank {len(multi)}, "
              f"sum nn over them {nbr_levels}; measured MG sends {meas[b]} -> per cycle per (level x neighbour) {meas[b] / 6 / max(nbr_levels, 1):.2f}; "
              f"coarsest {H[-1][1]}x{H[-1][2]} on {H[-1][3]}x{H[-1][4]}")
        for l in H: print("    ", l)
