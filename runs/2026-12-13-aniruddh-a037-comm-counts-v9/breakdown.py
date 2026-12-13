#!/usr/bin/env python3
"""Scouting slice (2026-12-13): split ours' projected network time in v9 (o017-layout-projection-v9) into momentum halos vs multigrid,
bytes vs messages, at the v9 points. Uses the registered v9proj.py and the pinned model (results/wt-model, 20bd4ce) unchanged.
PROJECTED, network ASSUMED. Run from the repo root: python3 results/scout-comm/breakdown.py <v9 record dir>"""
import contextlib, io, json, math, sys, copy
from pathlib import Path
rec = Path(sys.argv[1])
src = (rec / "v9proj.py").read_text().replace('OUT = Path("results/a037/v9")', 'OUT = Path("results/scout-comm/v9-out")')
ns = {"__name__": "v9"}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "v9proj", "exec"), ns)
geometry, NET0, CAL, P, SPAN, XO, BOX = ns["geometry"], ns["NET0"], ns["CAL"], ns["P"], ns["SPAN"], ns["XO"], ns["BOX"]
net = NET0; R = net["ranks_per_node"]; beta = R / net["node_bandwidth_Bps"]
out = {}
print(f"network (ASSUMED): alpha_p2p {net['alpha_p2p_s']*1e6:.1f} us, alpha_coll {net['alpha_coll_s']*1e6:.1f} us, "
      f"{net['node_bandwidth_Bps']/1e9:.1f} GB/s per node, {R} ranks per node; ours' latency exposure x {XO}")
for kind in ("strong", "weak"):
    print(f"\n{kind}: per rank per step (ms unless stated)")
    print("   p   | n/rank  | grid        | T     | comp  | lat: mom  mg-halo mg-red agg  coll | bw: mom   mg   | MB/step mom / mg | msgs/step mom / mg")
    for p, s_ in zip(P, SPAN[kind]):
        R_, o, f = ns["run"](kind, p, 1.0 * s_, CAL[kind][0], XO, 0.0)
        g = None
        # rebuild ours' geometry as run() does, then decompose step() at the chosen grid
        g0, _ = ns["m"]["variant"](); g = copy.deepcopy(g0); S = g["alltoall"]["per_step"] / 4.0
        g["decomp"] = "y-pencil"; g.pop("alltoall"); g["box_cells"] = list(BOX)
        MGM = ns["MGM"]
        g["pressure"] = {"model": "mg", "solves_per_step": S, "cost_factor": 1.0, "poisson_frac": 0.0, "iters": MGM["cycles_per_solve"],
                         "iters_per_decade": 0, "halo_planes": MGM["halo_planes"], "reductions_per_cycle": MGM["reductions_per_cycle"],
                         "agglomeration": MGM["agglomeration"]}
        Pg = o["grid"]; N = o["N"]; n = o["n_per_rank"]; cal = CAL[kind][0]
        c = geometry.law.pick(cal["cs"], n)
        hb, _, hm, _ = geometry.halo(N, Pg, g["halo"], cal)
        pr = g["pressure"]
        face, _, nbr, selfdir = geometry.faces(N, Pg)
        fb = sum(face[d] for d in "xyz" if not selfdir[d]); nn = sum(nbr[d] for d in "xyz" if not selfdir[d])
        cyc = pr["solves_per_step"] * pr["iters"]
        levels = math.ceil(math.log2(max(n, 2.0)) / 3) + math.ceil(math.log2(p) / 3)
        lg = math.ceil(math.log2(p))
        l_mom = hm * net["alpha_p2p_s"]; l_coll = c["k0"] * net["alpha_coll_s"] * lg
        msgs_mg = cyc * pr["halo_planes"] * nn * levels
        l_mgh = msgs_mg * net["alpha_p2p_s"]; l_mgr = cyc * pr["reductions_per_cycle"] * net["alpha_coll_s"] * lg
        ag = pr["agglomeration"]; grp, nco = ag["group"], ag["coarse_ranks"]
        nag = math.ceil(math.log(p / nco) / math.log(grp)) if p > nco else 0
        l_ag = cyc * (2 * nag * math.ceil(math.log2(grp)) * net["alpha_p2p_s"] + net["alpha_coll_s"] * math.ceil(math.log2(max(min(p, nco), 2))))
        b_mg = cyc * pr["halo_planes"] * 8.0 * fb * 4.0 / 3.0
        lat = XO * (l_mom + l_coll + l_mgh + l_mgr + l_ag)
        bw = (hb + b_mg) * beta
        chk = abs(lat - o["t_lat"]) / o["t_lat"] < 1e-9 and abs(bw - o["t_bw"]) / o["t_bw"] < 1e-9
        ms = lambda x: x * 1e3
        print(f" {p:6.0e} | {n:7.0f} | {str(tuple(int(x) for x in Pg)):11s} | {ms(o['T']):5.1f} | {ms(o['t_comp']):5.1f} | "
              f"{ms(XO*l_mom):5.2f} {ms(XO*l_mgh):6.2f} {ms(XO*l_mgr):5.2f} {ms(XO*l_ag):5.2f} {ms(XO*l_coll):4.2f} | "
              f"{ms(hb*beta):5.1f} {ms(b_mg*beta):5.1f} | {hb/1e6:6.2f} / {b_mg/1e6:6.2f} | {hm:6.0f} / {msgs_mg:6.0f}  {'ok' if chk else 'MISMATCH'}")
        out.setdefault(kind, []).append({"p": p, "n": n, "grid": list(Pg), "T": o["T"], "comp": o["t_comp"], "lat_mom": XO * l_mom,
            "lat_mg_halo": XO * l_mgh, "lat_mg_red": XO * l_mgr, "lat_agg": XO * l_ag, "lat_coll": XO * l_coll, "bw_mom": hb * beta,
            "bw_mg": b_mg * beta, "bytes_mom": hb, "bytes_mg": b_mg, "msgs_mom": hm, "msgs_mg": msgs_mg, "levels": levels, "nn": nn,
            "fb": fb, "reproduces_v9": chk})
json.dump(out, open("results/scout-comm/breakdown.json", "w"), indent=1)
