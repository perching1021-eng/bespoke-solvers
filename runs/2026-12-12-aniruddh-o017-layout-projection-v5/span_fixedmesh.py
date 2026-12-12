"""Strong scaling with the mesh fixed (128 x 128 boxes of 60x76x90 = 7680x76x11520, 1.7 % below the projection's 1e9-pimpleFoam-cell
problem): the best span over every smooth rank count p' in 0.7..1.4 p and every valid grid."""
import math, runpy
m = runpy.run_path("results/a019/span_projection.py", run_name="lib")
span_ratio, is_smooth, DX, DZ = m["span_ratio"], m["is_smooth"], m["DX"], m["DZ"]
Nx, Nz = 7680, 11520
for p in (1e3, 3e3, 1e4, 3e4, 1e5, 3e5, 1e6):
    best = None
    for pp in range(int(0.7 * p), int(1.4 * p) + 1):
        if not is_smooth(pp): continue
        for px in range(1, min(pp, Nx) + 1):
            if pp % px or Nx % px: continue
            pz = pp // px
            if Nz % pz: continue
            sp = span_ratio(Nx, Nz, DX, DZ, px, pz)
            if best is None or sp < best[0]: best = (sp, pp, px, pz)
    print(f"strong fixed mesh p~{p:8.0f}: best span {best[0]:.3f}, p' {best[1]}, grid {best[2]}x1x{best[3]} ({Nx//best[2]}x{Nz//best[3]} x-z cells/rank)")
