"""How low can the multigrid span get at large p if the mesh (whole 60x76x90 boxes, s x s arrangement) and the rank count are chosen
well? For each nominal p: s smooth within 0.85..1.15 sqrt(k), p' smooth within 0.7..1.4 p, every valid px x 1 x pz grid."""
import math, runpy, sys
m = runpy.run_path("results/a019/span_projection.py", run_name="lib")
span_ratio, is_smooth, DX, DZ = m["span_ratio"], m["is_smooth"], m["DX"], m["DZ"]
for kind in ("strong", "weak"):
    for p in (1e4, 3e4, 1e5, 3e5, 1e6):
        k = 1e9 / 60000 if kind == "strong" else 4 * p
        best = None
        for s in range(int(0.85 * math.sqrt(k)), int(1.15 * math.sqrt(k)) + 1):
            if not is_smooth(s): continue
            Nx, Nz = 60 * s, 90 * s
            for pp in range(int(0.7 * p), int(1.4 * p) + 1):
                if not is_smooth(pp): continue
                for px in range(1, min(pp, Nx) + 1):
                    if pp % px or Nx % px: continue
                    pz = pp // px
                    if Nz % pz: continue
                    sp = span_ratio(Nx, Nz, DX, DZ, px, pz)
                    if best is None or sp < best[0]: best = (sp, s, pp, px, pz, Nx * Nz // pp)
        sp, s, pp, px, pz, cpr = best
        print(f"{kind:6} p~{p:8.0f}: best span {sp:.3f} at s {s} ({60*s}x76x{90*s}), p' {pp}, grid {px}x1x{pz}, {cpr} x-z cells/rank ({60*s//px}x{90*s//pz})")
