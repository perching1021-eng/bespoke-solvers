#!/usr/bin/env python3
"""What it takes to project >= 1x vs pimpleFoam at 1e3-1e5, strong AND weak (Aniruddh 2026-12-12: below 1 is unacceptable).
Scenarios on top of project_options.py's variants, still the unmodified bench/model at main, PROJECTED, network ASSUMED:
  box=..., dt=...  : ours' box mesh and time step if a numerics change let a coarser mesh pass every gate (HYPOTHETICAL; per-cell costs
                     and per-cell all-to-all bytes kept from the 60x76x90 calibration)
  xlat=...         : latency exposure for ours (measured 1.60; 1.0 = injected delay costs exactly its length)
  halo=...         : scale on ours' halo field-planes (fewer bytes per halo exchange: HYPOTHETICAL)"""
import copy, io, contextlib, runpy, sys
sys.argv = ["x"]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, spec, xo, xf, calf, dt = m["geometry"], m["spec"], m["xo"], m["xf"], m["calf"], m["dt"]
def proj(kw, box=None, dt_o=None, xlat=None, halo=1.0, net=None):
    net = net or spec["network"]
    g, cal = m["variant"](**kw); sp = copy.deepcopy(spec); sp["network"] = net
    if box: g["box_cells"] = box
    if halo != 1.0: g["halo"]["edges"] *= halo; g["halo"]["faces"] *= halo
    sp["codes"]["ours"]["geometry"] = g
    po = geometry.project(cal, sp, "ours", xlat if xlat is not None else xo, net); pf = geometry.project(calf, sp, "openfoam", xf, net)
    d = dt_o or dt["ours"]
    return {k: [(f["T"] / dt["openfoam"]) / (o["T"] / d) for o, f in zip(po[k], pf[k])] for k in ("strong", "weak")}
A3 = dict(o16plus=True, o15=True, a04=True); A2 = dict(o16plus=True, o15=True)
S = [("all three, as measured", A3, {}),
     ("all three, xlat 1.0", A3, dict(xlat=1.0)),
     ("O-016+ & O-015 on 40x50x60 (dt 0.271)", A2, dict(box=[40, 50, 60], dt_o=0.270940837)),
     ("all three on 40x50x60 (dt 0.271)", A3, dict(box=[40, 50, 60], dt_o=0.270940837)),
     ("all three on 40x50x60, xlat 1.0", A3, dict(box=[40, 50, 60], dt_o=0.270940837, xlat=1.0)),
     ("all three on 60x76x90, halo x0.5", A3, dict(halo=0.5)),
     ("all three on 60x76x90, halo x0.5, xlat 1.0", A3, dict(halo=0.5, xlat=1.0)),
     ("all three on 40x50x60, halo x0.5, xlat 1.0", A3, dict(box=[40, 50, 60], dt_o=0.270940837, halo=0.5, xlat=1.0))]
L = ["| scenario (PROJECTED, spec network) | strong 1e3 / 1e4 / 1e5 | weak 1e3 / 1e4 / 1e5 | min |", "|---|---|---|---|"]
for name, kw, o in S:
    r = proj(kw, **o); mn = min(r["strong"] + r["weak"])
    L.append(f"| {name} | {' / '.join(f'{x:.2f}' for x in r['strong'])} | {' / '.join(f'{x:.2f}' for x in r['weak'])} | {mn:.2f}{' OK' if mn >= 1 else ''} |")
open("results/o016proj/scenarios.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
