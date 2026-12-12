#!/usr/bin/env python3
"""A-019 follow-up (orch 21:26Z on #78): PoissonMG::spanRatio (a line-by-line port, checked against test_procgrid's values) at the grids
the O-017 v4 projection picks for 'multigrid measured' (60x76x90 boxes, strong 1e9 pimpleFoam cells, weak 4 boxes per rank).
The projection's meshes and grids are continuous (pz = p / px); a real run uses whole boxes and integer, divisible grids. So for each
nominal p: the box arrangement s x s with s a smooth number (factors 2, 3, 5 only, so the hierarchy reaches a small coarsest grid),
rank counts p' within 0.7..1.4 p that are smooth, every valid px x 1 x pz grid, and per p' the best span and the span of the grid
whose px is closest (in log) to the projection's px. Usage: python3 results/a019/span_projection.py"""
import json, math, sys
AN, MF = 2.0, 3
def sf(n, mf):
    if n <= 1: return 1
    for f in (2, 3, 5, 7):
        if f <= mf and n % f == 0: return f
    return 1
def next_factors(NxG, NzG, hx, hz):
    fx, fz = sf(NxG, MF), sf(NzG, MF)
    if fx == 1 and fz == 1 and NxG * NzG > 64: fx, fz = sf(NxG, 7), sf(NzG, 7)
    if fx == 1 and fz == 1: return 1, 1
    hmin = min([h for h, f in ((hx, fx), (hz, fz)) if f > 1])
    fx = fx if (fx > 1 and hx < AN * hmin * (1 + 1e-12)) else 1
    fz = fz if (fz > 1 and hz < AN * hmin * (1 + 1e-12)) else 1
    return fx, fz
def group_size(p, n, f):
    for g in range(2, p):
        if p % g == 0 and (n * g) % f == 0: return g
    return p
def span_ratio(Nx, Nz, dx, dz, px, pz):
    if px < 1 or pz < 1 or Nx % px or Nz % pz: return 0.0
    p = px * pz; nx, nz = Nx // px, Nz // pz; span = ideal = 0.0
    while True:
        cells = Nx * Nz; span += cells / (px * pz); ideal += cells / p
        fx, fz = next_factors(Nx, Nz, dx, dz)
        if fx == 1 and fz == 1: break
        gx = group_size(px, nx, fx) if nx % fx else 1
        gz = group_size(pz, nz, fz) if nz % fz else 1
        px //= gx; pz //= gz; nx = nx * gx // fx; nz = nz * gz // fz; Nx //= fx; Nz //= fz; dx *= fx; dz *= fz
    return span / ideal
def coarsest(Nx, Nz, dx, dz):
    while True:
        fx, fz = next_factors(Nx, Nz, dx, dz)
        if fx == 1 and fz == 1: return Nx * Nz
        Nx //= fx; Nz //= fz; dx *= fx; dz *= fz
DX, DZ = 2 * math.pi / 60, math.pi / 90
# self-check against tests/test_procgrid.cpp (#78)
for (Nx, Nz, px, pz, want) in ((60, 90, 1, 2, 1.3757), (60, 90, 2, 1, 1.0116), (60, 90, 2, 2, 1.3988), (60, 90, 4, 1, 1.0867),
                               (60, 90, 1, 5, 1.0), (120, 180, 1, 4, 1.5764), (120, 180, 4, 1, 1.0210), (60, 90, 1, 4, 0.0)):
    got = span_ratio(Nx, Nz, DX, DZ, px, pz)
    assert abs(got - want) < 6e-5, (Nx, Nz, px, pz, got, want)
smooth = lambda n: n > 0 and all(True for _ in [0]) and (lambda m: [m := m // f for f in (2, 3, 5) for _ in range(64) if m % f == 0] and m == 1 or m == 1)(n)
def is_smooth(n):
    for f in (2, 3, 5):
        while n % f == 0: n //= f
    return n == 1
def nearest_smooth(x):
    best = None
    for n in range(max(1, int(x * 0.8)), int(x * 1.25) + 2):
        if is_smooth(n) and (best is None or abs(math.log(n / x)) < abs(math.log(best / x))): best = n
    return best
def main():
  proj = json.load(open(sys.argv[1] if len(sys.argv) > 1 else
                        ".collab/coord/runs/2026-12-12-aniruddh-o017-layout-projection-v4/layouts.json"))
  P = proj["P"]
  picks = {r["kind"]: r["grid"] for r in proj["rows"] if r["layout"] == "multigrid measured" and r["net"] == "injection"
           and r["cuts"] == "no cuts" and r["mesh"] == "60x76x90"}
  rows = []
  print("| kind | nominal p | mesh (whole boxes) | coarsest x-z cells | model px (continuous) | p' | best grid, span | model-like grid, span | grids with span <= 1.05 |")
  print("|---|---|---|---|---|---|---|---|---|")
  for kind in ("strong", "weak"):
      for i, p in enumerate(P):
          k = 1e9 / 60000 if kind == "strong" else 4 * p
          s = nearest_smooth(math.sqrt(k)); Nx, Nz = 60 * s, 90 * s
          mpx = picks[kind][i][0]
          cand = []
          for pp in range(int(0.7 * p), int(1.4 * p) + 1):
              if not is_smooth(pp): continue
              for px in range(1, pp + 1):
                  if pp % px or Nx % px: continue
                  pz = pp // px
                  if Nz % pz: continue
                  cand.append((pp, px, pz, span_ratio(Nx, Nz, DX, DZ, px, pz)))
          if not cand:
              print(f"| {kind} | {p:g} | {Nx}x76x{Nz} | | {mpx} | none | | | |"); continue
          pp0 = min({c[0] for c in cand}, key=lambda q: abs(math.log(q / p)))
          cs = [c for c in cand if c[0] == pp0]
          best = min(cs, key=lambda c: c[3])
          like = min(cs, key=lambda c: abs(math.log(c[1] / mpx)))
          good = sum(1 for c in cs if c[3] <= 1.05)
          rows.append(dict(kind=kind, p=p, mesh=[Nx, 76, Nz], p_real=pp0, best=best, model_like=like, n_ok=good, n=len(cs)))
          print(f"| {kind} | {p:g} | {Nx}x76x{Nz} | {coarsest(Nx, Nz, DX, DZ)} | {mpx} | {pp0} | {best[1]}x1x{best[2]}, {best[3]:.3f} | "
                f"{like[1]}x1x{like[2]}, {like[3]:.3f} | {good} of {len(cs)} |")
  json.dump(rows, open("results/a019/span_projection.json", "w"), indent=1)

if __name__ == "__main__":
    main()
