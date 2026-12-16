"""v11b (A-072): multigrid span for D1 boxes (60x50x48), the same search as results/a037/v9_span.py (v9's 'chosen' set) with the box
changed: Nx = 60 s, Nz = 48 s, box spacing ratio dx/dz = (4/60)/(2/48) = 1.6 (v9: (4/40)/(2/48) = 2.4, written there as (2 pi/40)/(pi/48)).
k = 1e9/60000 boxes (strong; pimpleFoam's stock box) or 4 p (weak), as v9. The v9 self-check (the solver's chooser on 40x50x48 boxes)
is kept as a check that the functions are v9's. Run from the repo root: python3 results/v11b/v11b_span.py"""
import json, math, runpy
m = runpy.run_path("results/a019/span_projection.py", run_name="lib")
span_ratio, is_smooth = m["span_ratio"], m["is_smooth"]
DX9, DZ = 2 * math.pi / 40, math.pi / 48
for (Nx, Nz, px, pz, want) in ((40, 48, 1, 2, 1.01), (40, 48, 1, 4, 1.04), (80, 96, 1, 2, 1.00), (80, 96, 1, 4, 1.01),
                               (160, 192, 1, 2, 1.00), (160, 192, 1, 4, 1.00)):
    got = span_ratio(Nx, Nz, DX9, DZ, px, pz)
    assert abs(got - want) < 0.005 + 1e-9, (Nx, Nz, px, pz, got, want)
BX, BZ = 60, 48
DX = 2 * math.pi / BX
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
smooth = [n for n in range(1, 1400001) if is_smooth(n)]
out = {"_doc": __doc__}
for kind in ("strong", "weak"):
    out[kind] = []
    for p in P:
        k = 1e9 / 60000 if kind == "strong" else 4 * p
        best = None
        for s in range(int(0.85 * math.sqrt(k)), int(1.15 * math.sqrt(k)) + 1):
            if not is_smooth(s): continue
            Nx, Nz = BX * s, BZ * s
            for pp in (n for n in smooth if 0.7 * p <= n <= 1.4 * p):
                g = math.gcd(pp, Nx)
                for px in (d for d in range(1, g + 1) if g % d == 0):
                    pz = pp // px
                    if Nz % pz: continue
                    sp = span_ratio(Nx, Nz, DX, DZ, px, pz)
                    if sp and (best is None or sp < best[0]): best = (sp, s, pp, px, pz)
        sp, s, pp, px, pz = best
        out[kind].append({"p": p, "span": round(sp, 3), "s": s, "mesh": f"{BX*s}x50x{BZ*s}", "p_real": pp, "grid": f"{px}x1x{pz}",
                          "block": f"{BX*s//px}x50x{BZ*s//pz}"})
        print(f"{kind:6} p~{p:8.0f}: best span {sp:.3f} at {BX*s}x50x{BZ*s}, p' {pp}, grid {px}x1x{pz}, block {BX*s//px}x50x{BZ*s//pz}")
json.dump(out, open("results/v11b/v11b_span.json", "w"), indent=1)
