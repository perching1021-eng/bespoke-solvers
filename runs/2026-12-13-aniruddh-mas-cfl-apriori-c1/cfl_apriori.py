#!/usr/bin/env python3
"""A-priori CFL split for the mean-advection shift (card mean-advection-shift, row 5): per y, dt*[(|U|+a u')/dx + a v'/dy + a w'/dz]
from C1 base face profiles (R4, R5), with a calibrated so the max equals the measured CFL target 1.0 at the run's dt. Then the same sum with
U removed (variant b, exact shift by U(y)) and with U - U_b (variant a, frame at the bulk velocity). Laptop analysis of existing profiles."""
import csv, json, sys
from pathlib import Path
def load(f):
    rows = [r for r in csv.reader(l for l in open(f) if not l.startswith("#"))]
    h = rows[0]; d = [dict(zip(h, map(float, r))) for r in rows[1:]]
    return d
out = {}
for name, d in (("R4", "results/c1real/c1-r4/C1-395b"), ("R5", "results/c1real/c1-r5/C1-395b")):
    pr = load(Path(d) / "profile_face.csv"); run = json.load(open(Path(d) / "run.json")); dt = run["results"]["dt"]
    nx, nz, lx, lz = 40, 48, 4.0, 2.0; dx, dz = lx / nx, lz / nz
    y = [r["y_over_delta"] for r in pr]; face = 0.0; dy = []
    for yc in y: w = 2 * (yc - face); dy.append(w); face += w
    Ub = 0.1335
    def terms(a, shift):
        res = []
        for r, h in zip(pr, dy):
            U = r["U"]; up, vp, wp = (max(r[c], 0) ** 0.5 for c in ("uu", "vv", "ww"))
            Ux = abs(U - shift(U)) + a * up
            res.append((dt * Ux / dx, dt * a * vp / h, dt * a * wp / dz))
        return res
    full = lambda a: max(sum(t) for t in terms(a, lambda U: 0.0))
    lo, hi = 0.0, 10.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if full(m) < 1.0 else (lo, m)
    a = (lo + hi) / 2
    o = {"dt": dt, "a_calibrated": a}
    for var, sh in (("full", lambda U: 0.0), ("b_shift_U(y)", lambda U: U), ("a_frame_Ub", lambda U: Ub)):
        t = terms(a, sh); s = [sum(x) for x in t]; j = max(range(len(s)), key=s.__getitem__)
        o[var] = {"max_sum": round(s[j], 4), "at_y": round(y[j], 4), "x,y,z": [round(v, 4) for v in t[j]]}
    o["dt_gain_b"] = round(o["full"]["max_sum"] / o["b_shift_U(y)"]["max_sum"], 3)
    o["dt_gain_a"] = round(o["full"]["max_sum"] / o["a_frame_Ub"]["max_sum"], 3)
    out[name] = o
    print(name, json.dumps(o))
json.dump(out, open("results/mas/cfl_apriori.json", "w"), indent=1)
