#!/usr/bin/env python3
"""A-055 (desk): A-054 v2 (poisson.mg_fp64_shift = 2^-16) on the REAL projection meshes: which levels of the solver's hierarchy run FP64
(min_j |diag/b_j| < 2^-16, diag = -2 (1/hx^2 + 1/hz^2); results/item3/shift_loss.py), and how much that adds to ours' MG halo bytes
(raw and node-share, scale_struct.py's fit, FP64 = 2x the FP32 bytes per face cell). The coarsest is FP64 anyway (coarse solve)."""
import io, contextlib, sys
sys.path.insert(0, "results/a055"); sys.path.insert(0, "results/item3")
with contextlib.redirect_stdout(io.StringIO()):
    from hier_np4 import hierarchy, next_factors
    import scale_struct as ss
from shift_loss import ycoeffs
B = ycoeffs(50); THR = 2.0 ** -16
def fp64(hx, hz):
    d = -2.0 * (1.0 / hx ** 2 + 1.0 / hz ** 2)
    return min(abs(d / v) for v in B) < THR
def walk(Nx, Nz, px, pz, Lx, Lz):
    hx, hz = Lx / Nx, Lz / Nz
    H = hierarchy(Nx, Nz, px, pz, hx, hz)
    # re-walk with spacings: coarse entries multiply h by the factor seen in the global counts
    out = []; prev = None
    for e in H:
        kind, NxG, NzG = e[0], e[1], e[2]
        if prev is not None and kind == "coarse":
            hx *= prev[1] / NxG; hz *= prev[2] / NzG
        out.append((e, hx, hz)); prev = e
    return out
def bytes_split(Nx, Nz, px, pz, Lx, Lz):
    W = walk(Nx, Nz, px, pz, Lx, Lz)
    raw = raw64 = eff = eff64 = 0.0; first = None; li = 0
    for (kind, NxG, NzG, qx, qz, nx, nz), hx, hz in W[:-1]:
        if kind == "agg": continue
        f = ss.CYC * ss.FB * ((2 * ss.NY * nz if qx > 1 else 0) + (2 * ss.NY * nx if qz > 1 else 0))
        act = max(1.0 / ss.R_NODE, qx * qz / (px * pz))
        m = 2.0 if fp64(hx, hz) else 1.0
        if m > 1 and first is None: first = li
        raw += f; raw64 += f * m; eff += f * act; eff64 += f * act * m; li += 1
    return {"first_fp64_level": first, "levels": li + 1, "raw_x": raw64 / raw, "eff_x": eff64 / eff}
if __name__ == "__main__":
    print("| problem | p | grid | first FP64 smoothed level (of) | MG bytes x (raw) | MG bytes x (node share) |")
    print("|---|---|---|---|---|---|")
    for j in range(5, 11):
        s = 2 ** j; px = pz = s // 2
        r = bytes_split(40 * s, 48 * s, px, pz, 4.0 * s, 2.0 * s)
        print(f"| weak | {px*pz} | {px}x{pz} | {r['first_fp64_level']} ({r['levels']}) | {r['raw_x']:.2f} | {r['eff_x']:.2f} |")
    for px, pz in ((32, 32), (64, 96), (128, 96), (256, 256), (512, 192), (512, 512), (1024, 768), (1024, 1024)):
        r = bytes_split(5120, 6144, px, pz, 512.0, 256.0)
        print(f"| strong | {px*pz} | {px}x{pz} | {r['first_fp64_level']} ({r['levels']}) | {r['raw_x']:.2f} | {r['eff_x']:.2f} |")
