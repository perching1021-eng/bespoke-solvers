#!/usr/bin/env python3
"""v10 'counts vs mpicount': per calibration block (np 4, 2x1x2), measured p2p sends and bytes per rank per step (long - short)
against the model (results/wt-model, 20bd4ce): non-MG halo (geometry.halo, the planes plan) + the multigrid term of geometry.step
(cyc * H * nn * levels messages, cyc * H * 8 * fb * 4/3 bytes) and collectives k0. Usage: counts.py <cal dir> [H] [label]"""
import json, math, sys, io, contextlib, runpy, copy
from pathlib import Path
sys.argv, args = ["x", "results/wt-model/bench"], sys.argv[1:]
with contextlib.redirect_stdout(io.StringIO()):
    m = runpy.run_path("results/o016proj/project_options.py")
geometry, sizes = m["geometry"], m["sizes"]
MGM = json.load(open("results/o017proj-v8/mg_measured.json"))
CAL = Path(args[0]); H = float(args[1]) if len(args) > 1 else MGM["halo_planes"]; label = args[2] if len(args) > 2 else CAL.name
lj = lambda p: json.loads(Path(p).read_text())
g0, _ = m["variant"](); S = g0["alltoall"]["per_step"] / 4.0
PTS = {"b8": (16, 16), "b12": (24, 24), "b16": (32, 32), "b32": (64, 64), "b36": (72, 72), "b48": (96, 96), "b64": (128, 128),
       "b96": (192, 192), "x22": (160, 192)}
def med_long(d, n):
    recs = [(lj(Path(d) / f"{n}-long-r{r}" / "record" / "record.json"), Path(d) / f"{n}-long-r{r}" / "record" / "record.json") for r in (1, 2, 3)]
    return str(sorted(recs, key=lambda x: x[0]["points"][0]["median_time_per_step_s"])[1][1])
rows = []
for name, (nx, nz) in PTS.items():
    q = geometry.per_step(lj(med_long(CAL, name)), lj(CAL / f"{name}-short-r1" / "record" / "record.json"))
    N, P, p = (nx, 50, nz), (2, 1, 2), 4
    n = nx * 50 * nz / p
    nb, sb, nm, sm = geometry.halo(N, P, g0["halo"])
    face, _, nbr, selfdir = geometry.faces(N, P)
    fb = sum(face[d] for d in "xyz" if not selfdir[d]); nn = sum(nbr[d] for d in "xyz" if not selfdir[d])
    cyc = S * MGM["cycles_per_solve"]
    levels = math.ceil(math.log2(max(n, 2.0)) / 3) + math.ceil(math.log2(p) / 3)
    mg_m, mg_b = cyc * H * nn * levels, cyc * H * 8.0 * fb * 4.0 / 3.0
    rows.append(dict(block=name, n=n, m_meas=q["m0"], b_meas=q["b0"], k_meas=q["k0"], halo_m=nm + sm, halo_b=nb + sb,
                     mg_m_meas=q["m0"] - (nm + sm), mg_b_meas=q["b0"] - (nb + sb), mg_m_model=mg_m, mg_b_model=mg_b, levels=levels))
print(f"## {label}: model H = {H:g}, cycles per step {S * MGM['cycles_per_solve']:g} (np 4, 2x1x2, per rank per step)")
print("| block | cells/rank | sends meas | non-MG halo model | MG sends meas | MG sends model | model/meas | MG bytes meas | MG bytes model | model/meas | collectives k0 |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    print(f"| {r['block']} | {r['n']:,.0f} | {r['m_meas']:.1f} | {r['halo_m']:.1f} | {r['mg_m_meas']:.1f} | {r['mg_m_model']:.0f} | {r['mg_m_model']/r['mg_m_meas']:.2f} | "
          f"{r['mg_b_meas']/1e6:.3f} MB | {r['mg_b_model']/1e6:.3f} MB | {r['mg_b_model']/r['mg_b_meas']:.2f} | {r['k_meas']:.2f} |")
json.dump(rows, open(Path("results/v10") / f"counts-{label}.json", "w"), indent=1)
