#!/usr/bin/env python3
"""o017-v8c-absolute (orch 06:58 UTC, for Aniruddh's strong-scaling plot): v8c's projection UNCHANGED (its proj.py executed as is, outputs
redirected to results/o017abs/), exporting absolute numbers for every p, strong and weak:
ours (v8c mixed, sized blocks): T_step and its parts t_comp, t_lat, t_bw; dt; T per unit simulated time = T_step / dt; cells per rank.
pimpleFoam: T_step (and parts), dt, T per unit simulated time, cells per rank.
Check: R(p) = (T_OF/dt_OF) / (T_ours/dt_ours) recomputed from these equals v8c's published rows (proj.json) exactly.
PROJECTED, network ASSUMED. Run from the repo root: python3 results/o017abs/proj_abs.py <v8c record dir>"""
import contextlib, io, json, sys
from pathlib import Path
rec = Path(sys.argv[1])
src = (rec / "proj.py").read_text().replace("results/o017proj-v8c/", "results/o017abs/v8c-")
ns = {"__name__": "v8c"}
argv = sys.argv[:]
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, str(rec / "proj.py"), "exec"), ns)
sys.argv = argv
geometry, spec, calf, xf, dt, NET0, copy = ns["geometry"], ns["spec"], ns["calf"], ns["xf"], ns["dt"], ns["NET0"], ns["copy"]
m, MGM, P, SPAN, calS, XO = ns["m"], ns["MGM"], ns["P"], ns["SPAN"], ns["calS"], ns["XO"]
def both(kind, p, F, cal, xo, phi):   # ns["run"]'s body, returning both codes' projections (no change to inputs or model)
    g0, _ = m["variant"]()
    g = copy.deepcopy(g0); S = g["alltoall"]["per_step"] / 4.0
    g["decomp"] = "y-pencil"; g.pop("alltoall")
    g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": F, "poisson_frac": phi,
                     "iters": MGM["cycles_per_solve"], "iters_per_decade": 0, "halo_planes": MGM["halo_planes"],
                     "reductions_per_cycle": MGM["reductions_per_cycle"], "agglomeration": MGM["agglomeration"]}
    sp = copy.deepcopy(spec); sp["network"] = NET0; sp["codes"]["ours"]["geometry"] = g
    sp["projection"]["ranks"] = [p]
    sp["projection"]["strong_cells"] = 1e9 if kind == "strong" else 4 * p * 40 * 50 * 30
    o = geometry.project(cal, sp, "ours", xo, NET0)[kind][0]; f = geometry.project(calf, sp, "openfoam", xf, NET0)[kind][0]
    return o, f
pub = json.loads((rec / "proj.json").read_text())["rows"]
key = "v8c direct mixed, sized blocks (A-027)"
out = {"_doc": __doc__, "P": P, "dt": {"ours": dt["ours"], "openfoam": dt["openfoam"]}, "xo_ours": XO, "strong": [], "weak": []}
L = []; ok = True
for kind in ("strong", "weak"):
    L += [f"\n**{kind}** (ours: v8c mixed, sized blocks; times in s; T/t = T_step / Δt, s per unit simulated time)", "",
          "| p | ours cells/rank | ours T_step | t_comp | t_lat | t_bw | ours T/t | OF cells/rank | OF T_step | OF T/t | R = OF/ours | v8c published |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, (p, sp_) in enumerate(zip(P, SPAN[kind])):
        o, f = both(kind, p, 1.0 * sp_, calS, XO, 0.0)
        to, tf = o["T"] / dt["ours"], f["T"] / dt["openfoam"]
        R = tf / to; Rp = pub[f"{key}|{kind}"][i]; ok &= (R == Rp)
        row = {"p": p, "ours": {"cells_per_rank": o["n_per_rank"], "T_step_s": o["T"], "t_comp_s": o["t_comp"], "t_lat_s": o["t_lat"],
                                "t_bw_s": o["t_bw"], "dt": dt["ours"], "T_per_unit_time_s": to, "dominant": o["dominant"]},
               "openfoam": {"cells_per_rank": f["n_per_rank"], "T_step_s": f["T"], "t_comp_s": f["t_comp"], "t_lat_s": f["t_lat"],
                            "t_bw_s": f["t_bw"], "dt": dt["openfoam"], "T_per_unit_time_s": tf, "dominant": f["dominant"]},
               "R": R, "R_published_v8c": Rp, "identical": R == Rp}
        out[kind].append(row)
        L.append(f"| {p:.0e} | {o['n_per_rank']:,.0f} | {o['T']:.4g} | {o['t_comp']:.3g} | {o['t_lat']:.3g} | {o['t_bw']:.3g} | {to:.4g} | "
                 f"{f['n_per_rank']:,.0f} | {f['T']:.4g} | {tf:.4g} | {R:.4f} | {Rp:.4f} |")
out["reproduces_v8c_exactly"] = ok
json.dump(out, open("results/o017abs/proj_abs.json", "w"), indent=1)
L.append(f"\nR recomputed from these absolute numbers equals v8c's published rows bit for bit: {ok}")
print("\n".join(L)); open("results/o017abs/proj_abs.md", "w").write("\n".join(L) + "\n")
