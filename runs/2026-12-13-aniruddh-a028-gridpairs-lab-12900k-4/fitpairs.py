import json, glob, statistics as st, sys, importlib.util, io, contextlib
spec = importlib.util.spec_from_file_location("sp", "/tmp/claude-1001/s/905782694083/scratchpad/span.py")
m = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(m)
R = "/home/bespoke/bespoke-solvers/results"
def load(d):
    t = {}
    for rec in sorted(glob.glob(f"{R}/{d}/*-long-r*/record/record.json")):
        name = rec.split("/")[-3]; c, _, r = name.split("-")
        j = json.load(open(rec)); run = (j.get("points") or j.get("results"))[0]["runs"][0]; s = run["steps"]
        t.setdefault(c, []).append((run["time_per_step_s"], run["timers"]["poisson_solve"] / s))
    return {c: (st.median(x[0] for x in v), st.median(x[1] for x in v), len(v)) for c, v in t.items()}
a = load("blockshape-m4"); b = load("gridpairs-np2-m4"); c4 = load("gridpairs-np4-m4")
mesh = {"s": (60, 90), "x": (120, 180), "y": (240, 360)}
def cfg(c): Nx, Nz = mesh[c[0]]; px, pz = int(c[1]), int(c[2]); return Nx, Nz, px, pz
pairs = [("s41", "s22", a), ("x41", "x22", a), ("s21", "s12", b), ("x21", "x12", b), ("y21", "y12", b), ("x22", "x14", c4), ("y22", "y14", c4)]
rows = []
for p, q, d in pairs:
    if p not in d or q not in d: continue
    (Tp, Sp, n1), (Tq, Sq, n2) = d[p], d[q]
    Np, Nzp, pxp, pzp = cfg(p); Nq, Nzq, pxq, pzq = cfg(q)
    sp_, sq_ = m.span(Np, Nzp, 3.0, 1.0, pxp, pzp), m.span(Nq, Nzq, 3.0, 1.0, pxq, pzq)
    nxp, nxq = Np / pxp, Nq / pxq
    rows.append((p, q, Tq / Tp, Sq / Sp, (Tq - Sq) / (Tp - Sp), sq_ / sp_, nxp, nxq, Sp / Tp))
    print(f"{p}->{q}: step {Tq/Tp:.3f}  solve {Sq/Sp:.3f}  rest {(Tq-Sq)/(Tp-Sp):.3f}  span {sp_:.3f}->{sq_:.3f} ({sq_/sp_:.3f})  nx {nxp:.0f}->{nxq:.0f}  solve frac {Sp/Tp:.2f}  rounds {n1},{n2}")
# fit r_mg: solve ratio = span ratio * (1 + r/nxq)/(1 + r/nxp); r_rest: rest ratio = (1 + r/nxq)/(1 + r/nxp)
import math
def fit(k, use_span):
    best = None
    for r10 in range(0, 801):
        r = r10 / 10
        e = 0
        for row in rows:
            pred = (row[5] if use_span else 1.0) * (1 + r / row[7]) / (1 + r / row[6])
            e += math.log(row[k] / pred) ** 2
        if best is None or e < best[1]: best = (r, e)
    return best
rm, em = fit(3, True); rr, er = fit(4, False)
print(f"fit: r_mg {rm} (rms log err {math.sqrt(em/len(rows)):.3f}), r_rest {rr} (rms {math.sqrt(er/len(rows)):.3f})")
for row in rows:
    ps = row[5] * (1 + rm / row[7]) / (1 + rm / row[6]); pr = (1 + rr / row[7]) / (1 + rr / row[6]); f = row[8]
    print(f"  {row[0]}->{row[1]}: solve meas {row[3]:.3f} pred {ps:.3f} | rest meas {row[4]:.3f} pred {pr:.3f} | step meas {row[2]:.3f} pred {f*ps+(1-f)*pr:.3f}")
print("--- whole-step model: n * (1 + k (s - 1)) * (1 + r0/nx); fit k, r0 on step ratios")
best = None
for k100 in range(0, 151, 2):
    k = k100 / 100
    for r in range(0, 61):
        e = 0
        for row in rows:
            sp_p = row[5]  # ratio only; need absolute spans
        e = sum(math.log(row[2] / ((1 + k * (S[row[1]] - 1)) / (1 + k * (S[row[0]] - 1)) * (1 + r / row[7]) / (1 + r / row[6]))) ** 2 for row in rows) if False else None
        break
    break
