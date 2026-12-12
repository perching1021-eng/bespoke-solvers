#!/usr/bin/env python3
"""O-016 step 1 (orch 2026-12-12 12:15 UTC): PROJECTED effect of cutting the all-to-all traffic, ours only, 1e3-1e5 ranks, strong
and weak, network ASSUMED. No solver code. Drives bench/model/geometry.py (main 647a824, unmodified) through scratch copies of
ours' geometry/calibration, calibrated exactly as scorecard v2 (manifest results/eval/scorecard-v2/manifest.json).

Options, expressed with the model's existing inputs:
  O-016  pressure once per RK step: alltoall.per_step 12 -> 4 (strict: nothing else changes).
         O-016+ adds what the same change implies but is ASSUMED until --mpicount/timers confirm it: (i) halo plan faces 12 -> 4,
         exchanges 10 -> 6 (project's u,v,w and phi face exchanges at the last stage only); (ii) compute: 2 of 3 Poisson solves'
         non-transpose work removed, using each calibration record's measured poisson-minus-transpose share of the step.
  O-015  FP32 transpose payloads: all-to-all bytes factor a2a_f x 0.5 (pack/convert cost ignored).
  A-004* distributed PCR in y: the y-sub-communicator transposes are dropped (alltoall comms [z], per_step halved). PCR's own
         log2(p_y) exchanges are NOT expressible with the model's inputs and are left out, so A-004* is an UPPER BOUND on its gain.
Run from the repo root: python3 results/o016proj/project_options.py [model_dir]
"""
import copy, json, statistics, sys
from pathlib import Path
MD = Path(sys.argv[1] if len(sys.argv) > 1 else "results/wt-merge/bench").resolve()
sys.path.insert(0, str(MD / "model")); sys.path.insert(0, str(MD))
import geometry, project as model  # noqa: E402
ROOT = Path.cwd(); BASE = ROOT / "results/eval/scorecard-v2"
spec = json.loads((MD / "eval/spec.json").read_text()); man = json.loads((BASE / "manifest.json").read_text())
load = lambda p: json.loads((Path(p) if Path(p).is_absolute() else BASE / p).read_text())
dt = man["dt"]; sizes = spec["performance"]["sizes"]

def xlat(code):
    le = model.latency_exposure(load(man["latency"][code]["base"]), load(man["latency"][code]["injected"]))
    return le["exposure"] if le["exposure"] is not None else 1.0

def calib(code, geom):
    return geometry.calibrate(geom, man["comm"][code], sizes, load)

def poisson_nt_share(size):  # median over repeats of (poisson - transpose) / step, from the long comm record
    runs = load(man["comm"]["ours"][size]["long"])["points"][0]["runs"]
    return statistics.median((u["timers"]["poisson"] - u["timers"].get("transpose", 0.0)) / u["timers"]["step"] for u in runs)

g0 = spec["codes"]["ours"]["geometry"]; cal0 = calib("ours", g0); xo, xf = xlat("ours"), xlat("openfoam")
calf = calib("openfoam", spec["codes"]["openfoam"]["geometry"])

def variant(o16=False, o16plus=False, o15=False, a04=False):
    g = copy.deepcopy(g0); cal = copy.deepcopy(cal0)
    if o16 or o16plus:
        g["alltoall"]["per_step"] = 4
    if o16plus:
        g["halo"]["faces"], g["halo"]["exchanges"] = 4, 6
        for c in cal["cs"]:
            t_new = c["t_step"] * (1 - 2 / 3 * poisson_nt_share(c["size"]))
            c["c_cell"] = max(t_new - c["t_mpi"], 0.0) / c["n0"]
    if o15:
        cal["a2a_f"] *= 0.5
    if a04:
        g["alltoall"]["comms"] = ["z"]; g["alltoall"]["per_step"] //= 2
    return g, cal

ROWS = [("as built (scorecard v2)", {}), ("O-016 strict: 12 -> 4 all-to-alls", dict(o16=True)),
        ("O-016+: also halo 12 -> 4 faces, 2/3 Poisson compute (ASSUMED)", dict(o16plus=True)),
        ("O-015: FP32 transposes (half the bytes)", dict(o15=True)),
        ("A-004*: no y-transposes (UPPER BOUND)", dict(a04=True)),
        ("O-016 + O-015", dict(o16=True, o15=True)), ("O-016+ + O-015", dict(o16plus=True, o15=True)),
        ("O-016 + A-004*", dict(o16=True, a04=True)), ("O-015 + A-004*", dict(o15=True, a04=True)),
        ("O-016+ + O-015 + A-004* (all three)", dict(o16plus=True, o15=True, a04=True))]

def run(net, label):
    sp = copy.deepcopy(spec); sp["network"] = net
    pf = geometry.project(calf, sp, "openfoam", xf, net)
    out = {"network": label, "rows": []}
    base = None
    for name, kw in ROWS:
        g, cal = variant(**kw); sp2 = copy.deepcopy(sp); sp2["codes"]["ours"]["geometry"] = g
        pr = geometry.project(cal, sp2, "ours", xo, net)
        row = {"option": name}
        for kind in ("strong", "weak"):
            row[kind] = [{"p": r["p"], "T": r["T"], "grid": r["grid"], "dominant": r["dominant"],
                          "speedup_vs_of": (f["T"] / dt["openfoam"]) / (r["T"] / dt["ours"])} for r, f in zip(pr[kind], pf[kind])]
        base = base or row
        for kind in ("strong", "weak"):
            for r, b in zip(row[kind], base[kind]):
                r["gain_vs_built"] = b["T"] / r["T"] - 1
        out["rows"].append(row)
    return out

def fmt(o):
    L = [f"## Network: {o['network']}", "", "| option | strong 1e3 / 1e4 / 1e5: x vs pimpleFoam | weak 1e3 / 1e4 / 1e5 | gain vs as built at 1e4 (strong / weak) | bound at 1e4 / 1e5 (strong) |",
         "|---|---|---|---|---|"]
    for r in o["rows"]:
        s = " / ".join(f"{x['speedup_vs_of']:.2f}" for x in r["strong"]); w = " / ".join(f"{x['speedup_vs_of']:.2f}" for x in r["weak"])
        g = f"{100*r['strong'][1]['gain_vs_built']:+.0f} % / {100*r['weak'][1]['gain_vs_built']:+.0f} %"
        b = f"{r['strong'][1]['dominant']} / {r['strong'][2]['dominant']}"
        L.append(f"| {r['option']} | {s} | {w} | {g} | {b} |")
    return "\n".join(L)

net0 = spec["network"]; net2 = dict(net0, node_bandwidth_Bps=2 * net0["node_bandwidth_Bps"])
res = [run(net0, "spec (ASSUMED: 12.5 GB/s per node, 2 us p2p, 3 us collective, 48 ranks/node)"), run(net2, "sensitivity: node bandwidth x2 (25 GB/s)")]
(ROOT / "results/o016proj/table.json").write_text(json.dumps({"x_lat": {"ours": xo, "openfoam": xf}, "dt": dt, "results": res}, indent=1, default=str))
txt = "\n\n".join(fmt(o) for o in res); (ROOT / "results/o016proj/table.md").write_text(txt + "\n"); print(txt)
print("\npoisson non-transpose share:", {s: round(poisson_nt_share(s), 3) for s in man["comm"]["ours"]}, " x_lat ours %.2f OF %.2f" % (xo, xf))
