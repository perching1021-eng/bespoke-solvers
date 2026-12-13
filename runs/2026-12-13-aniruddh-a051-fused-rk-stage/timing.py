#!/usr/bin/env python3
"""A-051 timing table from job 440's run.json files (lab-4): b = v8 keys + both reciprocal keys, bF = b + momentum.fused_stage,
t = b + momentum.tendency_fp32, tF = t + fused; order b bF t tF tF t bF b x 3 per size (x16 240x50x192 np 4, 300 steps; C1 40x50x48
np 4, 1505 steps). Medians of 6 per variant. 'step' = time_per_step_s (includes the one restart save at the end, the io timer);
'step-io' removes it. Usage: timing.py <check-m4 dir>"""
import json, statistics as st, sys
from pathlib import Path
D = Path(sys.argv[1]); t = {}
for d in sorted(p for p in D.glob("run-a051-t-*") if p.is_dir()):
    if not (d / "run.json").exists(): print("missing", d.name); continue
    j = json.load(open(d / "run.json")); _, _, _, s, r, k, _ = d.name.split("-"); res = j["results"]; tm = j["timers"]
    f = res["time_per_step_s"] * 1e3 / tm["step"]["mean"]   # timer means -> ms per step on the time_per_step scale
    step = res["time_per_step_s"] * 1e3
    t.setdefault((s, k), []).append({"step": step, "step-io": step - tm["io"]["mean"] * f, "momentum": tm["momentum"]["mean"] * f,
                                     "poisson": tm["poisson"]["mean"] * f, "halo": tm["halo"]["mean"] * f, "sgs": tm["sgs"]["mean"] * f})
cols = ("step", "step-io", "momentum", "poisson", "halo", "sgs")
order = {"b": 0, "bF": 1, "t": 2, "tF": 3}
print("| size | variant | n | " + " | ".join(f"{c} ms (median)" for c in cols) + " | step range, spread |")
print("|---|---|---|" + "---|" * len(cols) + "---|")
for (s, k), v in sorted(t.items(), key=lambda x: (x[0][0] != "x16", order.get(x[0][1], 9))):
    a = [x["step"] for x in v]; m = st.median(a)
    print(f"| {s} | {k} | {len(v)} | " + " | ".join(f"{st.median(x[c] for x in v):.3f}" for c in cols)
          + f" | {min(a):.3f}–{max(a):.3f}, {100 * (max(a) - min(a)) / m:.1f} % |")
print()
for s in ("x16", "c1"):
    for u, g in (("b", "bF"), ("t", "tF"), ("b", "t"), ("b", "tF")):
        if (s, u) in t and (s, g) in t:
            b, f = t[(s, u)], t[(s, g)]
            r = {c: st.median(x[c] for x in f) / st.median(x[c] for x in b) for c in cols}
            sep = max(x["step"] for x in f) < min(x["step"] for x in b) or min(x["step"] for x in f) > max(x["step"] for x in b)
            print(f"{s}: {g}/{u} step {r['step']:.4f} ({100 * (r['step'] - 1):+.1f} %), step-io {r['step-io']:.4f}, momentum {r['momentum']:.4f} "
                  f"({100 * (r['momentum'] - 1):+.1f} %), poisson {r['poisson']:.4f}; step ranges {'separate' if sep else 'OVERLAP'}")
