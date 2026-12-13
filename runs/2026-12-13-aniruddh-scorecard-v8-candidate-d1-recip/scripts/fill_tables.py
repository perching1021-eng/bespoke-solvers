#!/usr/bin/env python3
"""Markdown tables for the v8 D1+recip notes from the built card (results/eval/scorecard-v8-candidate-D1-recip/card.txt), the gate run.json
files and the pre-registered per-point predictions (results/v8d1/prereg-v8d1.md section 4). Prints to stdout; no claims of its own."""
import json, re, sys
from pathlib import Path
R = Path("/home/bespoke/bespoke-solvers/results")
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else R / "eval" / "scorecard-v8-candidate-D1-recip"; CONF = R / "v8d1" / "conf"
card = (OUT / "card.txt").read_text().splitlines()
Q = ["U+", "urms+", "vrms+", "wrms+", "uv+"]
NAME = {"U+": "$U^+$", "urms+": "$u'^+$", "vrms+": "$v'^+$", "wrms+": "$w'^+$", "uv+": "$-\\overline{u'v'}^+$"}

def section(title):
    i = next(k for k, l in enumerate(card) if l.startswith("== " + title))
    j = next((k for k in range(i + 1, len(card)) if card[k].startswith("== ")), len(card))
    return card[i + 1:j]

def bar_rows(lines):  # q eps sigma eps+k*s bar result
    out = {}
    for l in lines:
        f = l.split()
        if len(f) == 6 and f[0] in Q and f[5] in ("PASS", "FAIL"): out[f[0]] = (float(f[3]), float(f[4]), f[5])
    return out

acc = bar_rows(section("1."))
hold = bar_rows(section("2."))
refl = section("2b.")
ref = {}
for l in refl:
    f = l.split()
    if len(f) == 6 and f[0] in Q and f[5] in ("PASS", "FAIL") and (f[3].startswith("+") or f[3].startswith("-")):
        ref[f[0]] = (f[3], float(f[4]), f[5])
print("| q | bar | B.1 ε + 2σ | B.3b(a) change / tol | 590 ε + 2σ |\n|---|---|---|---|---|")
for q in Q:
    a, h = acc.get(q), hold.get(q); r = ref.get(q)
    print(f"| {NAME[q]} | {a[1]:.4f} | {a[0]:.4f} {a[2]} | {r[0].replace('-', '−')} / {r[1]:.4f} {r[2]} | {h[0]:.4f} {h[2]} |" if a and h and r else f"| {NAME[q]} | ? |")
rt = {}
for t in ("D1-395b", "D1-395r", "D1-590"):
    f = CONF / t / "run.json"
    if f.exists():
        d = json.loads(f.read_text())["results"]; rt[t] = (d["re_tau_force"], d["dt"], d["mesh"], d.get("momentum_reciprocal"))
print("\n" + "; ".join(f"{t}: Re_τ {v[0]:.1f}, window-mean dt {v[1]:.5f}, mesh {v[2]}, momentum_reciprocal {v[3]}" for t, v in rt.items()))
print("\nverdict lines:"); [print("  " + l.strip()) for l in card if "PASS" in l and ("refinement factor" in l or "config diff" in l or "Re_tau" in l or "averaging" in l)]

# timing
perf = {}
cur = None
for l in section("3."):
    m = re.match(r"\s*size=(\S+) machine=(\S+)", l)
    if m: cur = (m.group(1), m.group(2)); continue
    f = l.split()
    if cur and len(f) == 7 and f[0].isdigit(): perf[(cur[0], cur[1], int(f[0]))] = (float(f[1]), float(f[2]), float(f[3]), float(f[5]), f[6])
pre = {}
for l in (R / "v8d1" / "prereg-v8d1.md").read_text().splitlines():
    m = re.match(r"\| \**(stock|x4|x16) (\d)\** \| \**([\d.]+) / ([\d.]+)\** \| \**([\d.]+) \(([\d.]+)–([\d.]+)\)\** \| \**([\d.]+) \(([\d.]+)–([\d.]+)\)\** \|", l)
    if m:
        g = m.groups(); pre[(g[0], int(g[1]))] = tuple(float(x) for x in g[2:])
D1, M4 = "aniruddh-lab-12900k", "aniruddh-lab-12900k-4"
print("\n| size, np | d1 ms measured / predicted | lab-4 ms measured / predicted | speedup d1 (band) | speedup lab-4 (band) | quality d1 / lab-4 |\n|---|---|---|---|---|---|")
for s in ("stock", "x4", "x16"):
    for n in (1, 2, 4):
        a, b, p = perf.get((s, D1, n)), perf.get((s, M4, n)), pre.get((s, n))
        if not (a and b and p): print(f"| {s} {n} | ? |"); continue
        ina = "in" if p[3] <= a[3] <= p[4] else ("ABOVE" if a[3] > p[4] else "BELOW")
        inb = "in" if p[6] <= b[3] <= p[7] else ("ABOVE" if b[3] > p[7] else "BELOW")
        print(f"| {s} {n} | {1e3*a[0]:.2f} / {p[0]:.2f} | {1e3*b[0]:.2f} / {p[1]:.2f} | {a[3]:.2f} ({p[3]:.2f}–{p[4]:.2f}, {ina}) | "
              f"{b[3]:.2f} ({p[6]:.2f}–{p[7]:.2f}, {inb}) | {a[4]} / {b[4]} |")
print("\n" + "\n".join(l.strip() for l in card if "headline" in l or "replication" in l or "CLAIMABLE" in l or "VERDICT" in l))
# decomposition at x16 np 4
NO, NF = 16 * 60 * 50 * 48, 16 * 40 * 50 * 30
for m in (D1, M4):
    v = perf.get(("x16", m, 4))
    if v:
        co, cf = v[0] / NO * 1e9, v[1] / NF * 1e9; dt = rt.get("D1-395b", (0, v[2]))[1]
        print(f"decomp {m}: c_OF {cf:.0f} ns, c_ours {co:.1f} ns, ratio {cf/co:.2f}, x 1/2.40 = {cf/co/2.4:.2f}, x dt {dt:.6g}/0.2 = {cf/co/2.4*dt/0.2:.2f} (card {v[3]:.2f})")

# measured per-point timer shares (orch 17:37: report the momentum share per point so the per-point misses can be read against the uniform 0.777)
import statistics
PERF = {D1: R / "v8d1" / "perf-d1" / "perf-aniruddh-lab-12900k-m60x50x48-mgf2m7rcp", M4: R / "v8d1" / "perf-m4" / "perf-aniruddh-lab-12900k-4-m60x50x48-mgf2m7rcp"}
print("\n| size, np | momentum share d1 / lab-4 | poisson share d1 / lab-4 | sgs share d1 / lab-4 | repeats d1 / lab-4 |\n|---|---|---|---|---|")
for s in ("stock", "x4", "x16"):
    for n in (1, 2, 4):
        cells = []
        for m in (D1, M4):
            sh = {"momentum": [], "poisson": [], "sgs": []}
            for f in sorted((PERF[m] / f"ours-{s}" / "runs").glob(f"np{n}-t1-r*/run.json")):
                t = json.loads(f.read_text())["timers"]; st = t["step"]["mean"]
                for k in sh: sh[k].append(t[k]["mean"] / st)
            cells.append({k: (statistics.median(v) if v else float("nan")) for k, v in sh.items()} | {"n": len(sh["momentum"])})
        a, b = cells
        print(f"| {s} {n} | {a['momentum']:.3f} / {b['momentum']:.3f} | {a['poisson']:.3f} / {b['poisson']:.3f} | {a['sgs']:.3f} / {b['sgs']:.3f} | {a['n']} / {b['n']} |")
