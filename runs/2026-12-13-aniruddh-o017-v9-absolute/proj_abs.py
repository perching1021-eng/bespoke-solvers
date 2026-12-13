#!/usr/bin/env python3
"""o017-v9-absolute (orch 12:17 UTC item 5; as o017-v8c-absolute): v9's projection UNCHANGED (the registered record's v9proj.py executed as
is, its outputs redirected to results/a037/v9abs/v9-), exporting absolute numbers for every p, strong and weak, both codes:
T_step and its parts t_comp, t_lat, t_bw; dt; T per unit simulated time = T_step / dt; cells per rank; the dominant term.
Check: R(p) recomputed from these equals v9's registered rows (proj.json) exactly. PROJECTED, network ASSUMED (O-002 open).
Run from the repo root: python3 results/a037/v9abs/proj_abs.py <v9 record dir>"""
import contextlib, io, json, sys
from pathlib import Path
rec = Path(sys.argv[1]); OUT = Path("results/a037/v9abs")
src = (rec / "v9proj.py").read_text().replace('OUT = Path("results/a037/v9")', 'OUT = Path("results/a037/v9abs/v9-out")')
ns = {"__name__": "v9"}; argv = sys.argv[:]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, str(rec / "v9proj.py"), "exec"), ns)
sys.argv = argv
run, CAL, P, SPAN, XO, DT_OURS, dt = ns["run"], ns["CAL"], ns["P"], ns["SPAN"], ns["XO"], ns["DT_OURS"], ns["dt"]
pub = json.loads((rec / "proj.json").read_text())["rows"]
out = {"_doc": __doc__, "P": P, "dt": {"ours": DT_OURS, "openfoam": dt["openfoam"]}, "xo_ours": XO, "strong": [], "weak": []}
L = ["# o017-v9-absolute: v9's projection in absolute numbers (PROJECTED, network ASSUMED; O-002 open)"]; ok = True
for kind in ("strong", "weak"):
    L += [f"\n**{kind}** (ours: v9, 40x50x48 boxes; times in s; T/t = T_step / Δt, s per unit simulated time)", "",
          "| p | ours cells/rank | ours T_step | t_comp | t_lat | t_bw | ours T/t | OF cells/rank | OF T_step | OF t_comp | OF t_lat | OF t_bw | OF T/t | R = OF/ours | v9 registered |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, (p, s_) in enumerate(zip(P, SPAN[kind])):
        R, o, f = run(kind, p, 1.0 * s_, CAL[kind][0], XO, 0.0)
        to, tf = o["T"] / DT_OURS, f["T"] / dt["openfoam"]
        Rr = tf / to; Rp = pub[kind][i]; ok &= (Rr == Rp)
        out[kind].append({"p": p, "ours": {"cells_per_rank": o["n_per_rank"], "T_step_s": o["T"], "t_comp_s": o["t_comp"], "t_lat_s": o["t_lat"],
                                           "t_bw_s": o["t_bw"], "dt": DT_OURS, "T_per_unit_time_s": to, "dominant": o["dominant"]},
                          "openfoam": {"cells_per_rank": f["n_per_rank"], "T_step_s": f["T"], "t_comp_s": f["t_comp"], "t_lat_s": f["t_lat"],
                                       "t_bw_s": f["t_bw"], "dt": dt["openfoam"], "T_per_unit_time_s": tf, "dominant": f["dominant"]},
                          "R": Rr, "R_registered_v9": Rp, "identical": Rr == Rp})
        L.append(f"| {p:.0e} | {o['n_per_rank']:,.0f} | {o['T']:.4g} | {o['t_comp']:.3g} | {o['t_lat']:.3g} | {o['t_bw']:.3g} | {to:.4g} | "
                 f"{f['n_per_rank']:,.0f} | {f['T']:.4g} | {f['t_comp']:.3g} | {f['t_lat']:.3g} | {f['t_bw']:.3g} | {tf:.4g} | {Rr:.4f} | {Rp:.4f} |")
out["reproduces_v9_exactly"] = ok
L.append(f"\nR recomputed from these absolute numbers equals v9's registered rows bit for bit: {ok}")
json.dump(out, open(OUT / "proj_abs.json", "w"), indent=1)
print("\n".join(L)); (OUT / "proj_abs.md").write_text("\n".join(L) + "\n")
