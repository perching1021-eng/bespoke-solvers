"""v9: multigrid span ('chosen' set, as v5-v8c) for 40x50x48 boxes. Same functions as results/a019/span_projection.py (PoissonMG::spanRatio
port) and v5's span_search.py rule: per nominal p, the box arrangement s x s with s smooth within 0.85..1.15 sqrt(k), rank counts p' smooth
within 0.7..1.4 p, every valid px x 1 x pz grid; the best span. k = 1e9/60000 boxes (strong) or 4 p (weak). Box spacing dx/dz = (4/40)/(2/48).
Self-check against the solver's own chooser on 40x50x48 boxes (a036-v7-step0-lab-12900k): 1x1x2 1.01, 1x1x4 1.04 (stock); x4 1x1x2 1.00,
1x1x4 1.01; x16 1x1x2 1.00, 1x1x4 1.00 (two decimals as logged)."""
import json, math, runpy
m = runpy.run_path("results/a019/span_projection.py", run_name="lib")
span_ratio, is_smooth = m["span_ratio"], m["is_smooth"]
DX, DZ = 2 * math.pi / 40, math.pi / 48
for (Nx, Nz, px, pz, want) in ((40, 48, 1, 2, 1.01), (40, 48, 1, 4, 1.04), (80, 96, 1, 2, 1.00), (80, 96, 1, 4, 1.01),
                               (160, 192, 1, 2, 1.00), (160, 192, 1, 4, 1.00)):
    got = span_ratio(Nx, Nz, DX, DZ, px, pz)
    assert abs(got - want) < 0.005 + 1e-9, (Nx, Nz, px, pz, got, want)
P = [1000, 3000, 10000, 30000, 100000, 300000, 1000000]
smooth = [n for n in range(1, 1400001) if is_smooth(n)]
out = {}
for kind in ("strong", "weak"):
    out[kind] = []
    for p in P:
        k = 1e9 / 60000 if kind == "strong" else 4 * p
        best = None
        for s in range(int(0.85 * math.sqrt(k)), int(1.15 * math.sqrt(k)) + 1):
            if not is_smooth(s): continue
            Nx, Nz = 40 * s, 48 * s
            for pp in (n for n in smooth if 0.7 * p <= n <= 1.4 * p):
                g = math.gcd(pp, Nx)
                for px in (d for d in range(1, g + 1) if g % d == 0):
                    pz = pp // px
                    if Nz % pz: continue
                    sp = span_ratio(Nx, Nz, DX, DZ, px, pz)
                    if sp and (best is None or sp < best[0]): best = (sp, s, pp, px, pz)
        sp, s, pp, px, pz = best
        out[kind].append({"p": p, "span": round(sp, 3), "s": s, "mesh": f"{40*s}x50x{48*s}", "p_real": pp, "grid": f"{px}x1x{pz}",
                          "block": f"{40*s//px}x50x{48*s//pz}"})
        print(f"{kind:6} p~{p:8.0f}: best span {sp:.3f} at {40*s}x50x{48*s}, p' {pp}, grid {px}x1x{pz}, block {40*s//px}x50x{48*s//pz}")
json.dump(out, open("results/a037/v9_span.json", "w"), indent=1)
