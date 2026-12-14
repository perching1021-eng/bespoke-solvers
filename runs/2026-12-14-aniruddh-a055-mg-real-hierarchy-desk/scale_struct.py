#!/usr/bin/env python3
"""A-055 (desk): ours' MG halo messages, rounds and bytes per rank per step at scale on the solver's REAL hierarchy (hier_np4.py replicator,
agglomeration included), with the np 4 fit (fit_np4.py: 5.89 messages per cycle x level x neighbour, 25.5 bytes per cycle x level face
cell, FP32 mixed cycles), against geometry.step()'s MG terms (v10 base: Hm 7.12, Hb 6.92, levels ceil(log2 n/3)+ceil(log2 p/3), faces x 4/3,
nn 4 on every level). Integer meshes: weak 40s x 50 x 48s on (s/2)^2 ranks; strong 5120 x 50 x 6144 on px x pz."""
import io, contextlib, math, sys
sys.path.insert(0, "results/a055")
with contextlib.redirect_stdout(io.StringIO()):
    from hier_np4 import hierarchy
NY, CYC, FM, FB = 50, 6.0, 5.89, 25.5
HM, HB = 8 * 0.890, 8 * 0.865
R_NODE = 48   # spec network ranks_per_node (ASSUMED, O-002)
def real(Nx, Nz, px, pz, Lx, Lz):
    H = hierarchy(Nx, Nz, px, pz, Lx / Nx, Lz / Nz)
    nbr = faces = feff = 0; lev = 0; aggs = 0
    for kind, NxG, NzG, qx, qz, nx, nz in H[:-1]:
        if kind == "agg": aggs += 1; continue
        lev += 1
        act = max(1.0 / R_NODE, qx * qz / (px * pz))   # active share of a node's ranks: their bytes share the node's bandwidth
        if qx > 1: nbr += 2; faces += 2 * NY * nz; feff += 2 * NY * nz * act
        if qz > 1: nbr += 2; faces += 2 * NY * nx; feff += 2 * NY * nx * act
    return {"levels": lev + 1, "aggs": aggs, "msgs": CYC * FM * nbr, "bytes": CYC * FB * faces, "bytes_eff": CYC * FB * feff,
            "coarsest": H[-1][1:5]}
def model(Nx, Nz, px, pz):
    p = px * pz; n = Nx * NY * Nz / p
    L = math.ceil(math.log2(n) / 3) + math.ceil(math.log2(p) / 3)
    nx, nz = Nx / px, Nz / pz
    fb = 2 * NY * nz + 2 * NY * nx
    return {"levels": L, "msgs": CYC * HM * 4 * L, "bytes": CYC * HB * 8.0 * fb * 4.0 / 3.0}
rows = []
if __name__ == "__main__":
  print("| problem | p | grid | local x-z | levels model / real | aggs | MG msgs model / real | MG bytes model / real (MB) | bytes real/model | node-share bytes real/model |")
  print("|---|---|---|---|---|---|---|---|---|---|")
  for j in range(5, 11):   # weak
    s = 2 ** j; px = pz = s // 2; Nx, Nz = 40 * s, 48 * s
    r, m = real(Nx, Nz, px, pz, 4.0 * s, 2.0 * s), model(Nx, Nz, px, pz)
    print(f"| weak | {px*pz} | {px}x{pz} | {Nx//px}x{Nz//pz} | {m['levels']} / {r['levels']} | {r['aggs']} | {m['msgs']:.0f} / {r['msgs']:.0f} | "
          f"{m['bytes']/1e6:.3f} / {r['bytes']/1e6:.3f} | {r['bytes']/m['bytes']:.2f} | {r['bytes_eff']/m['bytes']:.2f} |")
  for px, pz in ((32, 32), (64, 96), (128, 96), (256, 256), (512, 192), (512, 512), (1024, 768), (1024, 1024)):   # strong
    Nx, Nz = 5120, 6144
    if Nx % px or Nz % pz: continue
    r, m = real(Nx, Nz, px, pz, 512.0, 256.0), model(Nx, Nz, px, pz)
    print(f"| strong | {px*pz} | {px}x{pz} | {Nx//px}x{Nz//pz} | {m['levels']} / {r['levels']} | {r['aggs']} | {m['msgs']:.0f} / {r['msgs']:.0f} | "
          f"{m['bytes']/1e6:.4f} / {r['bytes']/1e6:.4f} | {r['bytes']/m['bytes']:.2f} | {r['bytes_eff']/m['bytes']:.2f} |")
